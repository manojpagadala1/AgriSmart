import requests
from django.conf import settings
from django.db.models import Q
from drf_spectacular.utils import extend_schema
from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import MarketPrice
from .serializers import MarketPriceSerializer
from .services import ensure_reference_prices_loaded, sync_agmarknet_live_prices


class MarketPriceListView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(responses={200: dict})
    def get(self, request):
        ensure_reference_prices_loaded()
        qs = MarketPrice.objects.all()

        crop = request.query_params.get("crop")
        location = request.query_params.get("location")
        state = request.query_params.get("state")

        if crop:
            qs = qs.filter(crop_name__icontains=crop)
        if location:
            qs = qs.filter(Q(market_location__icontains=location) | Q(state__icontains=location))
        if state:
            qs = qs.filter(state__icontains=state)

        crops = list(MarketPrice.objects.values_list("crop_name", flat=True).distinct().order_by("crop_name"))
        locations = list(
            MarketPrice.objects.values_list("market_location", flat=True)
            .distinct()
            .order_by("market_location")
        )

        return Response(
            {
                "live_api_configured": bool(settings.AI_CONFIG.get("DATA_GOV_API_KEY")),
                "available_crops": crops,
                "available_locations": locations,
                "results": MarketPriceSerializer(qs[:200], many=True).data,
            }
        )


class MarketPriceHistoryView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(responses={200: MarketPriceSerializer(many=True)})
    def get(self, request):
        ensure_reference_prices_loaded()
        crop = request.query_params.get("crop")
        location = request.query_params.get("location")
        qs = MarketPrice.objects.all().order_by("recorded_date")
        if crop:
            qs = qs.filter(crop_name__iexact=crop)
        if location:
            qs = qs.filter(market_location__icontains=location)
        return Response(MarketPriceSerializer(qs, many=True).data)


class MarketPriceSyncView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(request=dict, responses={200: dict})
    def post(self, request):
        commodity = request.data.get("crop")
        state = request.data.get("state")
        try:
            result = sync_agmarknet_live_prices(commodity=commodity, state=state)
            return Response(result)
        except requests.RequestException:
            return Response(
                {"detail": "Unable to reach data.gov.in Agmarknet API right now."},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )
