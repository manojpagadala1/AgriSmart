def evaluate_soil_health(record) -> dict:
    """Compute transparent agronomic health indicators from NPK and pH values."""
    n, p, k, ph = record.nitrogen, record.phosphorus, record.potassium, record.ph

    def classify_level(val, low, high):
        if val < low:
            return "Low"
        if val > high:
            return "High"
        return "Optimal"

    n_status = classify_level(n, 50, 120)
    p_status = classify_level(p, 25, 75)
    k_status = classify_level(k, 25, 80)

    if ph < 5.5:
        ph_status = "Strongly Acidic"
    elif ph < 6.0:
        ph_status = "Slightly Acidic"
    elif ph <= 7.5:
        ph_status = "Optimal (Neutral)"
    elif ph <= 8.2:
        ph_status = "Slightly Alkaline"
    else:
        ph_status = "Strongly Alkaline"

    # Weighted soil health score (0-100)
    score = 0
    score += 25 if n_status == "Optimal" else (15 if n_status == "High" else 10)
    score += 25 if p_status == "Optimal" else (15 if p_status == "High" else 10)
    score += 25 if k_status == "Optimal" else (15 if k_status == "High" else 10)
    if 6.0 <= ph <= 7.5:
        score += 25
    elif 5.5 <= ph <= 8.0:
        score += 16
    else:
        score += 6

    overall = "Healthy" if score >= 80 else ("Moderate" if score >= 55 else "Needs Attention")

    return {
        "health_score": score,
        "overall_status": overall,
        "nitrogen_status": n_status,
        "phosphorus_status": p_status,
        "potassium_status": k_status,
        "ph_status": ph_status,
    }
