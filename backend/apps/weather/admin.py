from django.contrib import admin
from .models import WeatherQueryLog


@admin.register(WeatherQueryLog)
class WeatherQueryLogAdmin(admin.ModelAdmin):
    list_display = ("resolved_name", "user", "temperature_c", "humidity_pct", "source", "fetched_at")
