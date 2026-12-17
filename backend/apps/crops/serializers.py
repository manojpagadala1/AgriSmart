from rest_framework import serializers
from .models import Crop, CropActivity


class CropActivitySerializer(serializers.ModelSerializer):
    crop_name = serializers.CharField(source="crop.name", read_only=True)

    class Meta:
        model = CropActivity
        fields = ("id", "crop", "crop_name", "activity_type", "description", "activity_date", "created_at")
        read_only_fields = ("id", "crop_name", "created_at")


class CropSerializer(serializers.ModelSerializer):
    farm_name = serializers.CharField(source="farm.name", read_only=True)
    farm_location = serializers.CharField(source="farm.location", read_only=True)
    activities = CropActivitySerializer(many=True, read_only=True)

    class Meta:
        model = Crop
        fields = (
            "id",
            "user",
            "farm",
            "farm_name",
            "farm_location",
            "name",
            "variety",
            "season",
            "growth_stage",
            "area_allocated_acres",
            "planting_date",
            "expected_harvest_date",
            "actual_harvest_date",
            "estimated_yield_kg",
            "actual_yield_kg",
            "notes",
            "activities",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "user", "farm_name", "farm_location", "activities", "created_at", "updated_at")

    def validate_farm(self, farm):
        request = self.context.get("request")
        if request and not request.user.is_admin_role and farm.user_id != request.user.id:
            raise serializers.ValidationError("You can only assign crops to your own farms.")
        return farm

    def validate(self, attrs):
        planting = attrs.get("planting_date", getattr(self.instance, "planting_date", None))
        expected = attrs.get("expected_harvest_date", getattr(self.instance, "expected_harvest_date", None))
        actual = attrs.get("actual_harvest_date", getattr(self.instance, "actual_harvest_date", None))
        if planting and expected and expected < planting:
            raise serializers.ValidationError(
                {"expected_harvest_date": "Expected harvest date cannot be earlier than planting date."}
            )
        if planting and actual and actual < planting:
            raise serializers.ValidationError(
                {"actual_harvest_date": "Actual harvest date cannot be earlier than planting date."}
            )
        return attrs
