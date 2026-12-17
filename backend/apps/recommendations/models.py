from django.conf import settings
from django.db import models
from apps.farms.models import Farm


class CropRecommendationLog(models.Model):
    """Persists ML crop recommendation runs for farmer history and admin AI monitoring."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="crop_recommendations"
    )
    farm = models.ForeignKey(
        Farm, on_delete=models.SET_NULL, null=True, blank=True, related_name="crop_recommendations"
    )
    nitrogen = models.FloatField()
    phosphorus = models.FloatField()
    potassium = models.FloatField()
    temperature = models.FloatField()
    humidity = models.FloatField()
    ph = models.FloatField()
    rainfall = models.FloatField()
    location = models.CharField(max_length=150, blank=True)
    season = models.CharField(max_length=50, blank=True)
    top_crop = models.CharField(max_length=100)
    confidence_pct = models.FloatField()
    result_payload = models.JSONField(default=dict)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]


class FertilizerRecommendationLog(models.Model):
    """Persists soil-nutrient fertilizer guidance queries."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="fertilizer_recommendations"
    )
    crop_name = models.CharField(max_length=120, blank=True)
    nitrogen = models.FloatField(null=True, blank=True)
    phosphorus = models.FloatField(null=True, blank=True)
    potassium = models.FloatField(null=True, blank=True)
    ph = models.FloatField(null=True, blank=True)
    result_payload = models.JSONField(default=dict)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
