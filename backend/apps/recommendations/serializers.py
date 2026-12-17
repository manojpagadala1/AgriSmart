from rest_framework import serializers
from .models import CropRecommendationLog, FertilizerRecommendationLog


class CropRecommendationInputSerializer(serializers.Serializer):
    farm = serializers.IntegerField(required=False, allow_null=True)
    nitrogen = serializers.FloatField(min_value=0, max_value=500)
    phosphorus = serializers.FloatField(min_value=0, max_value=500)
    potassium = serializers.FloatField(min_value=0, max_value=500)
    temperature = serializers.FloatField(min_value=-10, max_value=60)
    humidity = serializers.FloatField(min_value=0, max_value=100)
    ph = serializers.FloatField(min_value=0, max_value=14)
    rainfall = serializers.FloatField(min_value=0, max_value=5000)
    location = serializers.CharField(required=False, allow_blank=True, max_length=150)
    season = serializers.CharField(required=False, allow_blank=True, max_length=50)


class FertilizerRecommendationInputSerializer(serializers.Serializer):
    crop_name = serializers.CharField(required=False, allow_blank=True, max_length=120)
    nitrogen = serializers.FloatField(required=False, allow_null=True, min_value=0, max_value=500)
    phosphorus = serializers.FloatField(required=False, allow_null=True, min_value=0, max_value=500)
    potassium = serializers.FloatField(required=False, allow_null=True, min_value=0, max_value=500)
    ph = serializers.FloatField(required=False, allow_null=True, min_value=0, max_value=14)


class CropRecommendationLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = CropRecommendationLog
        fields = "__all__"


class FertilizerRecommendationLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = FertilizerRecommendationLog
        fields = "__all__"
