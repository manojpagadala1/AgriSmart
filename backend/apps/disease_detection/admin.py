from django.contrib import admin
from .models import DiseasePrediction


@admin.register(DiseasePrediction)
class DiseasePredictionAdmin(admin.ModelAdmin):
    list_display = ("user", "crop_label", "predicted_condition", "is_trained_model", "created_at")
    list_filter = ("is_trained_model", "model_status")
