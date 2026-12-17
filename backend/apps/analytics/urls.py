from django.urls import path
from .views import AdminDashboardView, FarmerDashboardView

urlpatterns = [
    path("farmer-dashboard/", FarmerDashboardView.as_view(), name="farmer-dashboard"),
    path("admin-dashboard/", AdminDashboardView.as_view(), name="admin-dashboard"),
]
