from django.db.models import Q
from rest_framework import permissions, viewsets
from apps.accounts.permissions import IsOwnerOrAdmin
from .models import Farm
from .serializers import FarmSerializer


class FarmViewSet(viewsets.ModelViewSet):
    queryset = Farm.objects.all()
    serializer_class = FarmSerializer
    permission_classes = [permissions.IsAuthenticated, IsOwnerOrAdmin]

    def get_queryset(self):
        user = self.request.user
        qs = Farm.objects.select_related("user").prefetch_related("crops")
        if not user.is_admin_role:
            qs = qs.filter(user=user)

        search = self.request.query_params.get("search")
        soil_type = self.request.query_params.get("soil_type")
        if search:
            qs = qs.filter(Q(name__icontains=search) | Q(location__icontains=search))
        if soil_type:
            qs = qs.filter(soil_type=soil_type)
        return qs

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
