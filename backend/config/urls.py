"""Root URL Configuration for AgriSmart AI."""
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from drf_spectacular.utils import extend_schema
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response


@extend_schema(responses={200: dict})
@api_view(["GET"])
@permission_classes([AllowAny])
def health_check(request):
    return Response(
        {
            "status": "ok",
            "service": "AgriSmart AI Backend",
            "db_engine": settings.DB_ENGINE,
        }
    )


urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/health/", health_check, name="health-check"),
    # OpenAPI / Swagger API Documentation
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger-ui"),
    # Modular Django Apps
    path("api/auth/", include("apps.accounts.urls")),
    path("api/farms/", include("apps.farms.urls")),
    path("api/crops/", include("apps.crops.urls")),
    path("api/soil/", include("apps.soil.urls")),
    path("api/recommendations/", include("apps.recommendations.urls")),
    path("api/disease-detection/", include("apps.disease_detection.urls")),
    path("api/assistant/", include("apps.ai_assistant.urls")),
    path("api/knowledge-base/", include("apps.knowledge_base.urls")),
    path("api/weather/", include("apps.weather.urls")),
    path("api/irrigation/", include("apps.irrigation.urls")),
    path("api/market-prices/", include("apps.market_prices.urls")),
    path("api/finance/", include("apps.finance.urls")),
    path("api/analytics/", include("apps.analytics.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
