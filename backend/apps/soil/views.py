from django.db.models import Avg
from rest_framework import permissions, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from apps.accounts.permissions import IsOwnerOrAdmin
from .models import SoilRecord
from .serializers import SoilRecordSerializer
from .services import evaluate_soil_health


class SoilRecordViewSet(viewsets.ModelViewSet):
    queryset = SoilRecord.objects.all()
    serializer_class = SoilRecordSerializer
    permission_classes = [permissions.IsAuthenticated, IsOwnerOrAdmin]

    def get_queryset(self):
        user = self.request.user
        qs = SoilRecord.objects.select_related("farm", "user")
        if not user.is_admin_role:
            qs = qs.filter(user=user)
        farm_id = self.request.query_params.get("farm")
        if farm_id:
            qs = qs.filter(farm_id=farm_id)
        return qs

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    @action(detail=False, methods=["get"], url_path="summary")
    def summary(self, request):
        qs = self.get_queryset()
        latest = qs.first()
        agg = qs.aggregate(
            avg_n=Avg("nitrogen"),
            avg_p=Avg("phosphorus"),
            avg_k=Avg("potassium"),
            avg_ph=Avg("ph"),
            avg_temp=Avg("temperature"),
            avg_humidity=Avg("humidity"),
            avg_rainfall=Avg("rainfall"),
        )
        return Response(
            {
                "total_records": qs.count(),
                "averages": {k: round(v, 2) if v is not None else None for k, v in agg.items()},
                "latest_record": SoilRecordSerializer(latest).data if latest else None,
                "latest_health": evaluate_soil_health(latest) if latest else None,
            }
        )
