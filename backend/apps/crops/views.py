from django.db.models import Q
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from apps.accounts.permissions import IsOwnerOrAdmin
from .models import Crop, CropActivity
from .serializers import CropActivitySerializer, CropSerializer


class CropViewSet(viewsets.ModelViewSet):
    queryset = Crop.objects.all()
    serializer_class = CropSerializer
    permission_classes = [permissions.IsAuthenticated, IsOwnerOrAdmin]

    def get_queryset(self):
        user = self.request.user
        qs = Crop.objects.select_related("farm", "user").prefetch_related("activities")
        if not user.is_admin_role:
            qs = qs.filter(user=user)

        search = self.request.query_params.get("search")
        stage = self.request.query_params.get("growth_stage")
        farm_id = self.request.query_params.get("farm")
        season = self.request.query_params.get("season")

        if search:
            qs = qs.filter(Q(name__icontains=search) | Q(variety__icontains=search) | Q(farm__name__icontains=search))
        if stage:
            qs = qs.filter(growth_stage=stage)
        if farm_id:
            qs = qs.filter(farm_id=farm_id)
        if season:
            qs = qs.filter(season=season)
        return qs

    def perform_create(self, serializer):
        crop = serializer.save(user=self.request.user)
        CropActivity.objects.create(
            crop=crop,
            activity_type="Planting Recorded",
            description=f"Planted {crop.name} ({crop.variety or 'Standard'}) on {crop.farm.name}.",
            activity_date=crop.planting_date,
        )

    def perform_update(self, serializer):
        prev_stage = self.get_object().growth_stage
        crop = serializer.save()
        if crop.growth_stage != prev_stage:
            from django.utils import timezone

            CropActivity.objects.create(
                crop=crop,
                activity_type="Stage Updated",
                description=f"Growth stage updated from {prev_stage} to {crop.growth_stage}.",
                activity_date=timezone.now().date(),
            )

    @action(detail=True, methods=["get", "post"], url_path="activities")
    def activities(self, request, pk=None):
        crop = self.get_object()
        if request.method == "GET":
            serializer = CropActivitySerializer(crop.activities.all(), many=True)
            return Response(serializer.data)

        data = {**request.data, "crop": crop.id}
        serializer = CropActivitySerializer(data=data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)
