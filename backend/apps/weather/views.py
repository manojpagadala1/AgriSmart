import requests
from drf_spectacular.utils import extend_schema
from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import WeatherQueryLog
from .services import WeatherServiceError, fetch_weather


class CurrentWeatherView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(responses={200: dict})
    def get(self, request):
        location = request.query_params.get("location") or request.user.location or "Hyderabad"
        lat = request.query_params.get("lat")
        lon = request.query_params.get("lon")
        try:
            lat_f = float(lat) if lat else None
            lon_f = float(lon) if lon else None
            weather_data = fetch_weather(location=location, lat=lat_f, lon=lon_f)
        except WeatherServiceError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        except requests.RequestException:
            return Response(
                {
                    "detail": "Unable to reach the live weather API right now. Please verify network connectivity or try again shortly."
                },
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )

        WeatherQueryLog.objects.create(
            user=request.user,
            location_query=location,
            resolved_name=weather_data["location"]["resolved_name"],
            latitude=weather_data["location"]["latitude"] or 0.0,
            longitude=weather_data["location"]["longitude"] or 0.0,
            source=weather_data["source"],
            temperature_c=weather_data["current"].get("temperature_c"),
            humidity_pct=weather_data["current"].get("humidity_pct"),
        )
        return Response(weather_data)


class WeatherHistoryView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(responses={200: dict})
    def get(self, request):
        logs = WeatherQueryLog.objects.filter(user=request.user)[:10]
        return Response(
            [
                {
                    "id": log.id,
                    "location_query": log.location_query,
                    "resolved_name": log.resolved_name,
                    "temperature_c": log.temperature_c,
                    "humidity_pct": log.humidity_pct,
                    "source": log.source,
                    "fetched_at": log.fetched_at,
                }
                for log in logs
            ]
        )
