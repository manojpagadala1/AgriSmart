from drf_spectacular.utils import extend_schema
from rest_framework import generics, permissions, status
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.response import Response
from rest_framework.views import APIView

from ai_services.disease_detection.model import WEIGHTS_PATH, analyze_leaf_image
from ai_services.llm.assistant import analyze_plant_photo
from apps.accounts.permissions import IsOwnerOrAdmin
from apps.crops.models import Crop
from .models import DiseasePrediction
from .serializers import DiseasePredictionSerializer, DiseaseUploadSerializer


class DiseasePredictView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser]
    serializer_class = DiseaseUploadSerializer

    @extend_schema(request=DiseaseUploadSerializer, responses={201: dict})
    def post(self, request):
        serializer = DiseaseUploadSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        crop_obj = None
        if data.get("crop"):
            qs = Crop.objects.filter(id=data["crop"])
            if not request.user.is_admin_role:
                qs = qs.filter(user=request.user)
            crop_obj = qs.first()
            if not crop_obj:
                return Response(
                    {"detail": "Referenced crop was not found for your account."},
                    status=status.HTTP_404_NOT_FOUND,
                )

        record = DiseasePrediction.objects.create(
            user=request.user,
            crop=crop_obj,
            crop_label=data.get("crop_label") or (crop_obj.name if crop_obj else ""),
            image=data["image"],
            predicted_condition="Pending",
            notes=data.get("notes", ""),
        )

        try:
            analysis = analyze_leaf_image(record.image.path)
        except ValueError as exc:
            record.delete()
            return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)

        if not analysis["is_trained_model"]:
            vision_result = analyze_plant_photo(
                record.image.path,
                crop_name=data.get("crop_label") or (crop_obj.name if crop_obj else ""),
            )
            if vision_result["success"]:
                analysis["vision_analysis"] = vision_result["answer"]
                analysis["vision_model"] = vision_result["model"]
            else:
                analysis["vision_error"] = vision_result["error"]

        record.predicted_condition = analysis["predicted_condition"]
        record.confidence_pct = analysis["confidence_pct"]
        record.is_trained_model = analysis["is_trained_model"]
        record.model_status = analysis["model_status"]
        record.opencv_metrics = analysis["opencv_preprocessing"]
        record.care_guidance = analysis["care_guidance"]
        record.save()

        return Response(
            {
                "prediction": DiseasePredictionSerializer(record, context={"request": request}).data,
                "analysis": analysis,
            },
            status=status.HTTP_201_CREATED,
        )


class DiseaseHistoryListView(generics.ListAPIView):
    serializer_class = DiseasePredictionSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        qs = DiseasePrediction.objects.select_related("user", "crop")
        if not self.request.user.is_admin_role:
            qs = qs.filter(user=self.request.user)
        return qs

    def list(self, request, *args, **kwargs):
        resp = super().list(request, *args, **kwargs)
        return Response(
            {
                "trained_weights_present": WEIGHTS_PATH.exists(),
                "results": resp.data.get("results", resp.data) if isinstance(resp.data, dict) else resp.data,
            }
        )


class DiseasePredictionDetailView(generics.RetrieveDestroyAPIView):
    serializer_class = DiseasePredictionSerializer
    permission_classes = [permissions.IsAuthenticated, IsOwnerOrAdmin]
    queryset = DiseasePrediction.objects.all()
