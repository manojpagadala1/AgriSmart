from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .views import IoTDeviceViewSet

router = DefaultRouter()
router.register("", IoTDeviceViewSet, basename="iot-device")

urlpatterns = [
    path("", include(router.urls)),
]
