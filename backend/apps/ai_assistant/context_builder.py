from apps.crops.models import Crop
from apps.farms.models import Farm
from apps.soil.models import SoilRecord


def build_farmer_context(user) -> str:
    """Gather verified farm, crop, and latest soil measurements to ground assistant responses."""
    farms = list(Farm.objects.filter(user=user)[:5])
    crops = list(Crop.objects.filter(user=user).select_related("farm")[:8])
    latest_soil = SoilRecord.objects.filter(user=user).select_related("farm").first()

    parts = []
    if user.location:
        parts.append(f"Farmer Location: {user.location}")
    if farms:
        farm_str = "; ".join(
            f"{f.name} ({f.area_acres} acres, {f.soil_type} soil, {f.location})" for f in farms
        )
        parts.append(f"Farms: {farm_str}")
    if crops:
        crop_str = "; ".join(
            f"{c.name} ({c.growth_stage}, {c.season} season on {c.farm.name})" for c in crops
        )
        parts.append(f"Active/Recent Crops: {crop_str}")
    if latest_soil:
        parts.append(
            f"Latest Soil Test ({latest_soil.label}): N={latest_soil.nitrogen}, P={latest_soil.phosphorus}, "
            f"K={latest_soil.potassium}, pH={latest_soil.ph}, Temp={latest_soil.temperature}°C, "
            f"Humidity={latest_soil.humidity}%, Rainfall={latest_soil.rainfall}mm"
        )
    return "\n".join(parts)
