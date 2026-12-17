from rest_framework import serializers
from .models import SoilRecord
from .services import evaluate_soil_health


class SoilRecordSerializer(serializers.ModelSerializer):
    farm_name = serializers.CharField(source="farm.name", read_only=True, default=None)
    health_indicators = serializers.SerializerMethodField()

    class Meta:
        model = SoilRecord
        fields = (
            "id",
            "user",
            "farm",
            "farm_name",
            "label",
            "nitrogen",
            "phosphorus",
            "potassium",
            "ph",
            "temperature",
            "humidity",
            "rainfall",
            "organic_carbon_pct",
            "notes",
            "recorded_at",
            "created_at",
            "health_indicators",
        )
        read_only_fields = ("id", "user", "farm_name", "created_at", "health_indicators")

    def get_health_indicators(self, obj) -> dict:
        return evaluate_soil_health(obj)

    def validate_farm(self, farm):
        request = self.context.get("request")
        if farm and request and not request.user.is_admin_role and farm.user_id != request.user.id:
            raise serializers.ValidationError("You can only link soil records to your own farms.")
        return farm
