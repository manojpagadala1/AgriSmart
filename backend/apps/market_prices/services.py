import csv
from datetime import datetime
from pathlib import Path
import requests
from django.conf import settings
from .models import MarketPrice

AGMARKNET_RESOURCE_URL = "https://api.data.gov.in/resource/9ef84268-d588-465a-a308-a864a43d0070"


def ensure_reference_prices_loaded() -> int:
    """Load clearly labelled sample historical market prices from datasets/ if DB is empty."""
    if MarketPrice.objects.exists():
        return 0
    csv_path = Path(settings.PROJECT_ROOT) / "datasets" / "sample_market_prices.csv"
    if not csv_path.exists():
        return 0

    created_count = 0
    with csv_path.open("r", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        for row in reader:
            _, created = MarketPrice.objects.get_or_create(
                crop_name=row["crop_name"].strip(),
                variety=row.get("variety", "FAQ").strip(),
                market_location=row["market_location"].strip(),
                recorded_date=datetime.strptime(row["recorded_date"].strip(), "%Y-%m-%d").date(),
                source=row["source"].strip(),
                defaults={
                    "state": row["state"].strip(),
                    "min_price": float(row["min_price"]),
                    "max_price": float(row["max_price"]),
                    "modal_price": float(row["modal_price"]),
                    "unit": row.get("unit", "INR / Quintal").strip(),
                    "is_live_api": False,
                },
            )
            if created:
                created_count += 1
    return created_count


def sync_agmarknet_live_prices(commodity: str | None = None, state: str | None = None) -> dict:
    """Fetch live Agmarknet mandi prices from India data.gov.in when DATA_GOV_API_KEY is configured."""
    api_key = settings.AI_CONFIG.get("DATA_GOV_API_KEY", "").strip()
    if not api_key:
        return {
            "synced": False,
            "configured": False,
            "detail": (
                "DATA_GOV_API_KEY is not configured in backend .env. "
                "Displaying clearly labelled historical reference data from datasets/sample_market_prices.csv."
            ),
            "records_added": 0,
        }

    params = {"api-key": api_key, "format": "json", "limit": 50}
    if commodity:
        params["filters[commodity]"] = commodity
    if state:
        params["filters[state]"] = state

    resp = requests.get(AGMARKNET_RESOURCE_URL, params=params, timeout=15)
    resp.raise_for_status()
    payload = resp.json()
    records = payload.get("records", [])

    added = 0
    for rec in records:
        try:
            arrival_date = datetime.strptime(rec["arrival_date"], "%d/%m/%Y").date()
            _, created = MarketPrice.objects.update_or_create(
                crop_name=rec.get("commodity", "").strip(),
                variety=rec.get("variety", "FAQ").strip(),
                market_location=rec.get("market", "").strip(),
                recorded_date=arrival_date,
                source="data.gov.in Agmarknet Live API",
                defaults={
                    "state": rec.get("state", "").strip(),
                    "min_price": float(rec.get("min_price") or 0),
                    "max_price": float(rec.get("max_price") or 0),
                    "modal_price": float(rec.get("modal_price") or 0),
                    "unit": "INR / Quintal",
                    "is_live_api": True,
                },
            )
            if created:
                added += 1
        except (KeyError, ValueError):
            continue

    return {
        "synced": True,
        "configured": True,
        "detail": f"Fetched {len(records)} records from data.gov.in Agmarknet API ({added} new).",
        "records_added": added,
    }
