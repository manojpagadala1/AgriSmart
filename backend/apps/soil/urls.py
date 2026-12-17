from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .views import SoilRecordViewSet

router = DefaultRouter()
router.register("", SoilRecordViewSet, basename="soil-record")

urlpatterns = [
    path("", include(router.urls)),
]
