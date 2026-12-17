from django.conf import settings
from django.db import models
from apps.crops.models import Crop


class DiseasePrediction(models.Model):
    """Stores plant leaf image uploads, OpenCV/PyTorch analysis, and saved predictions."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="disease_predictions"
    )
    crop = models.ForeignKey(
        Crop, on_delete=models.SET_NULL, null=True, blank=True, related_name="disease_predictions"
    )
    crop_label = models.CharField(max_length=120, blank=True)
    image = models.ImageField(upload_to="leaf_uploads/%Y/%m/")
    predicted_condition = models.CharField(max_length=200)
    confidence_pct = models.FloatField(null=True, blank=True)
    is_trained_model = models.BooleanField(default=False)
    model_status = models.CharField(max_length=40, default="demo_untrained")
    opencv_metrics = models.JSONField(default=dict)
    care_guidance = models.JSONField(default=list)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.predicted_condition} ({self.user.username})"
