from decimal import Decimal
from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models
from apps.farms.models import Farm


class Crop(models.Model):
    """Tracks a crop cycle planted on a specific farm."""

    class GrowthStage(models.TextChoices):
        PLANNED = "planned", "Planned"
        GERMINATION = "germination", "Germination"
        VEGETATIVE = "vegetative", "Vegetative"
        FLOWERING = "flowering", "Flowering"
        FRUITING = "fruiting", "Fruiting / Grain Filling"
        RIPENING = "ripening", "Ripening"
        HARVESTED = "harvested", "Harvested"

    class Season(models.TextChoices):
        KHARIF = "Kharif", "Kharif (Monsoon)"
        RABI = "Rabi", "Rabi (Winter)"
        ZAID = "Zaid", "Zaid (Summer)"
        PERENNIAL = "Perennial", "Perennial"

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="crops")
    farm = models.ForeignKey(Farm, on_delete=models.CASCADE, related_name="crops")
    name = models.CharField(max_length=120)
    variety = models.CharField(max_length=120, blank=True)
    season = models.CharField(max_length=30, choices=Season.choices, default=Season.KHARIF)
    growth_stage = models.CharField(
        max_length=30, choices=GrowthStage.choices, default=GrowthStage.GERMINATION
    )
    area_allocated_acres = models.DecimalField(
        max_digits=8, decimal_places=2, validators=[MinValueValidator(Decimal("0.01"))], default=1.0
    )
    planting_date = models.DateField()
    expected_harvest_date = models.DateField(null=True, blank=True)
    actual_harvest_date = models.DateField(null=True, blank=True)
    estimated_yield_kg = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    actual_yield_kg = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-planting_date", "-created_at"]

    def __str__(self) -> str:
        return f"{self.name} @ {self.farm.name} ({self.growth_stage})"


class CropActivity(models.Model):
    """Logs agronomic operations and stage transitions for crop history."""

    crop = models.ForeignKey(Crop, on_delete=models.CASCADE, related_name="activities")
    activity_type = models.CharField(max_length=80)
    description = models.TextField()
    activity_date = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-activity_date", "-created_at"]

    def __str__(self) -> str:
        return f"{self.crop.name} - {self.activity_type} ({self.activity_date})"
