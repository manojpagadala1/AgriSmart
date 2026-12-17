from django.contrib import admin
from .models import CropRecommendationLog, FertilizerRecommendationLog


@admin.register(CropRecommendationLog)
class CropRecommendationLogAdmin(admin.ModelAdmin):
    list_display = ("user", "top_crop", "confidence_pct", "season", "created_at")


@admin.register(FertilizerRecommendationLog)
class FertilizerRecommendationLogAdmin(admin.ModelAdmin):
    list_display = ("user", "crop_name", "nitrogen", "phosphorus", "potassium", "ph", "created_at")
