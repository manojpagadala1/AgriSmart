from rest_framework import serializers
from .models import Farm


class FarmSerializer(serializers.ModelSerializer):
    owner_username = serializers.CharField(source="user.username", read_only=True)
    crops_count = serializers.IntegerField(source="crops.count", read_only=True)

    class Meta:
        model = Farm
        fields = (
            "id",
            "user",
            "owner_username",
            "name",
            "location",
            "latitude",
            "longitude",
            "area_acres",
            "soil_type",
            "irrigation_method",
            "notes",
            "crops_count",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "user", "owner_username", "crops_count", "created_at", "updated_at")
