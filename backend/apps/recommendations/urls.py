from django.urls import path
from .views import CropRecommendationView, FertilizerRecommendationView

urlpatterns = [
    path("crop/", CropRecommendationView.as_view(), name="recommend-crop"),
    path("fertilizer/", FertilizerRecommendationView.as_view(), name="recommend-fertilizer"),
]
