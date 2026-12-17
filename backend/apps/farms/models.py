from decimal import Decimal
from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models


class Farm(models.Model):
    """Represents a farmer's agricultural land parcel."""

    class SoilType(models.TextChoices):
        ALLUVIAL = "Alluvial", "Alluvial"
        BLACK = "Black", "Black (Regur)"
        RED = "Red", "Red"
        LATERITE = "Laterite", "Laterite"
        SANDY = "Sandy", "Sandy"
        CLAY = "Clay", "Clay"
        LOAMY = "Loamy", "Loamy"
        SILTY = "Silty", "Silty"

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="farms")
    name = models.CharField(max_length=150)
    location = models.CharField(max_length=200)
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    area_acres = models.DecimalField(
        max_digits=10, decimal_places=2, validators=[MinValueValidator(Decimal("0.01"))]
    )
    soil_type = models.CharField(max_length=50, choices=SoilType.choices, default=SoilType.LOAMY)
    irrigation_method = models.CharField(max_length=80, blank=True, default="Drip / Rainfed")
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.name} ({self.location})"
