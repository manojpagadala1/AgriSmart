from django.conf import settings
from django.db import models


class WeatherQueryLog(models.Model):
    """Stores recent weather lookups for user convenience and auditability."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="weather_queries"
    )
    location_query = models.CharField(max_length=150)
    resolved_name = models.CharField(max_length=200)
    latitude = models.FloatField()
    longitude = models.FloatField()
    source = models.CharField(max_length=120)
    temperature_c = models.FloatField(null=True, blank=True)
    humidity_pct = models.FloatField(null=True, blank=True)
    fetched_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-fetched_at"]

    def __str__(self) -> str:
        return f"{self.resolved_name} ({self.source})"
