from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.utils import timezone
from apps.farms.models import Farm


class SoilRecord(models.Model):
    """Stores soil nutrient & environmental measurements for a farm or standalone test."""

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="soil_records")
    farm = models.ForeignKey(
        Farm, on_delete=models.SET_NULL, null=True, blank=True, related_name="soil_records"
    )
    label = models.CharField(max_length=120, default="Field Soil Sample")
    nitrogen = models.FloatField(validators=[MinValueValidator(0), MaxValueValidator(500)])
    phosphorus = models.FloatField(validators=[MinValueValidator(0), MaxValueValidator(500)])
    potassium = models.FloatField(validators=[MinValueValidator(0), MaxValueValidator(500)])
    ph = models.FloatField(validators=[MinValueValidator(0.0), MaxValueValidator(14.0)])
    temperature = models.FloatField(validators=[MinValueValidator(-20.0), MaxValueValidator(65.0)])
    humidity = models.FloatField(validators=[MinValueValidator(0.0), MaxValueValidator(100.0)])
    rainfall = models.FloatField(validators=[MinValueValidator(0.0), MaxValueValidator(5000.0)])
    organic_carbon_pct = models.FloatField(
        null=True, blank=True, validators=[MinValueValidator(0.0), MaxValueValidator(20.0)]
    )
    notes = models.TextField(blank=True)
    recorded_at = models.DateTimeField(default=timezone.now)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-recorded_at", "-created_at"]

    def __str__(self) -> str:
        return f"{self.label} (N:{self.nitrogen}, P:{self.phosphorus}, K:{self.potassium}, pH:{self.ph})"
