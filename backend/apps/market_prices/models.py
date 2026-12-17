from django.db import models


class MarketPrice(models.Model):
    """Stores crop mandi/market prices with explicit source attribution and date."""

    crop_name = models.CharField(max_length=120, db_index=True)
    variety = models.CharField(max_length=120, blank=True, default="FAQ")
    market_location = models.CharField(max_length=150, db_index=True)
    state = models.CharField(max_length=100, db_index=True)
    min_price = models.DecimalField(max_digits=10, decimal_places=2)
    max_price = models.DecimalField(max_digits=10, decimal_places=2)
    modal_price = models.DecimalField(max_digits=10, decimal_places=2)
    unit = models.CharField(max_length=40, default="INR / Quintal")
    recorded_date = models.DateField(db_index=True)
    source = models.CharField(max_length=200)
    is_live_api = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-recorded_date", "crop_name"]
        unique_together = ("crop_name", "variety", "market_location", "recorded_date", "source")

    def __str__(self) -> str:
        return f"{self.crop_name} @ {self.market_location} ({self.recorded_date}): {self.modal_price}"
