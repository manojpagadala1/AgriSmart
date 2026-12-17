from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .views import FinancialTransactionViewSet

router = DefaultRouter()
router.register("", FinancialTransactionViewSet, basename="finance")

urlpatterns = [
    path("", include(router.urls)),
]
