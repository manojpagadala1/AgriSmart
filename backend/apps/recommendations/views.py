from drf_spectacular.utils import extend_schema
from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from ai_services.crop_recommendation.predictor import (
    load_crop_model,
    predict_crops,
    recommend_fertilizer,
)
from apps.farms.models import Farm
from .models import CropRecommendationLog, FertilizerRecommendationLog
from .serializers import (
    CropRecommendationInputSerializer,
    CropRecommendationLogSerializer,
    FertilizerRecommendationInputSerializer,
    FertilizerRecommendationLogSerializer,
)


class CropRecommendationView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = CropRecommendationInputSerializer

    @extend_schema(responses={200: dict})
    def get(self, request):
        qs = CropRecommendationLog.objects.all()
        if not request.user.is_admin_role:
            qs = qs.filter(user=request.user)
        _, metadata = load_crop_model()
        return Response(
            {
                "model_metadata": {
                    "trained": metadata is not None,
                    "algorithm": metadata.get("model_type") if metadata else None,
                    "dataset": metadata.get("dataset_path") if metadata else None,
                    "test_accuracy": metadata.get("test_accuracy") if metadata else None,
                    "cv_5fold_mean_accuracy": metadata.get("cv_5fold_mean_accuracy") if metadata else None,
                },
                "history": CropRecommendationLogSerializer(qs[:20], many=True).data,
            }
        )

    def post(self, request):
        serializer = CropRecommendationInputSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        farm_obj = None
        if data.get("farm"):
            farm_qs = Farm.objects.filter(id=data["farm"])
            if not request.user.is_admin_role:
                farm_qs = farm_qs.filter(user=request.user)
            farm_obj = farm_qs.first()
            if not farm_obj:
                return Response(
                    {"detail": "Referenced farm was not found for your account."},
                    status=status.HTTP_404_NOT_FOUND,
                )

        result = predict_crops(
            nitrogen=data["nitrogen"],
            phosphorus=data["phosphorus"],
            potassium=data["potassium"],
            temperature=data["temperature"],
            humidity=data["humidity"],
            ph=data["ph"],
            rainfall=data["rainfall"],
            location=data.get("location"),
            season=data.get("season"),
        )
        if not result.get("model_trained"):
            return Response(result, status=status.HTTP_503_SERVICE_UNAVAILABLE)

        top = result["recommendations"][0]
        log = CropRecommendationLog.objects.create(
            user=request.user,
            farm=farm_obj,
            nitrogen=data["nitrogen"],
            phosphorus=data["phosphorus"],
            potassium=data["potassium"],
            temperature=data["temperature"],
            humidity=data["humidity"],
            ph=data["ph"],
            rainfall=data["rainfall"],
            location=data.get("location", ""),
            season=data.get("season", ""),
            top_crop=top["crop"],
            confidence_pct=top["confidence_pct"],
            result_payload=result,
        )
        return Response({"id": log.id, **result}, status=status.HTTP_201_CREATED)


class FertilizerRecommendationView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = FertilizerRecommendationInputSerializer

    @extend_schema(responses={200: FertilizerRecommendationLogSerializer(many=True)})
    def get(self, request):
        qs = FertilizerRecommendationLog.objects.all()
        if not request.user.is_admin_role:
            qs = qs.filter(user=request.user)
        return Response(FertilizerRecommendationLogSerializer(qs[:20], many=True).data)

    def post(self, request):
        serializer = FertilizerRecommendationInputSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        result = recommend_fertilizer(
            nitrogen=data.get("nitrogen"),
            phosphorus=data.get("phosphorus"),
            potassium=data.get("potassium"),
            ph=data.get("ph"),
            crop_name=data.get("crop_name"),
        )
        if not result.get("complete"):
            return Response(result, status=status.HTTP_400_BAD_REQUEST)

        log = FertilizerRecommendationLog.objects.create(
            user=request.user,
            crop_name=data.get("crop_name", ""),
            nitrogen=data.get("nitrogen"),
            phosphorus=data.get("phosphorus"),
            potassium=data.get("potassium"),
            ph=data.get("ph"),
            result_payload=result,
        )
        return Response({"id": log.id, **result}, status=status.HTTP_201_CREATED)
