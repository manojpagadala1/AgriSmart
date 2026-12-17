from django.contrib import admin
from .models import MarketPrice


@admin.register(MarketPrice)
class MarketPriceAdmin(admin.ModelAdmin):
    list_display = ("crop_name", "market_location", "state", "modal_price", "recorded_date", "source")
    list_filter = ("crop_name", "state", "is_live_api")
