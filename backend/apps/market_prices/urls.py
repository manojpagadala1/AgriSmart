from django.urls import path
from .views import MarketPriceHistoryView, MarketPriceListView, MarketPriceSyncView

urlpatterns = [
    path("", MarketPriceListView.as_view(), name="market-price-list"),
    path("history/", MarketPriceHistoryView.as_view(), name="market-price-history"),
    path("sync-live/", MarketPriceSyncView.as_view(), name="market-price-sync"),
]
