from rest_framework import serializers
from .models import MarketPrice


class MarketPriceSerializer(serializers.ModelSerializer):
    class Meta:
        model = MarketPrice
        fields = (
            "id",
            "crop_name",
            "variety",
            "market_location",
            "state",
            "min_price",
            "max_price",
            "modal_price",
            "unit",
            "recorded_date",
            "source",
            "is_live_api",
        )
