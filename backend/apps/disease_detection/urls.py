from django.urls import path
from .views import DiseaseHistoryListView, DiseasePredictView, DiseasePredictionDetailView

urlpatterns = [
    path("predict/", DiseasePredictView.as_view(), name="disease-predict"),
    path("history/", DiseaseHistoryListView.as_view(), name="disease-history"),
    path("history/<int:pk>/", DiseasePredictionDetailView.as_view(), name="disease-detail"),
]
