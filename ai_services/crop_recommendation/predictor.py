"""
Crop & Fertilizer recommendation inference services.
Uses the trained Scikit-learn RandomForest model + ICAR/FAO agronomic soil rules.
"""
import json
from pathlib import Path
import joblib
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / "crop_model.joblib"
METADATA_PATH = BASE_DIR / "model_metadata.json"

SEASON_CROP_HINTS = {
    "Kharif": {"rice", "maize", "cotton", "jute", "pigeonpeas", "mungbean", "blackgram", "banana", "papaya", "coconut"},
    "Rabi": {"chickpea", "lentil", "kidneybeans", "grapes", "apple", "orange", "pomegranate"},
    "Zaid": {"watermelon", "muskmelon", "mungbean", "mothbeans"},
    "Perennial": {"coconut", "mango", "banana", "coffee", "papaya", "orange", "pomegranate", "apple", "grapes"},
}


def load_crop_model():
    if not MODEL_PATH.exists() or not METADATA_PATH.exists():
        return None, None
    model = joblib.load(MODEL_PATH)
    metadata = json.loads(METADATA_PATH.read_text(encoding="utf-8"))
    return model, metadata


def _explain_crop_fit(crop_name: str, inputs: dict, profiles: dict, season: str | None) -> list[str]:
    reasons = []
    profile = profiles.get(crop_name, {})
    for feat, label, unit in [
        ("N", "Nitrogen", "kg/ha"),
        ("P", "Phosphorus", "kg/ha"),
        ("K", "Potassium", "kg/ha"),
        ("ph", "Soil pH", ""),
        ("temperature", "Temperature", "°C"),
        ("humidity", "Humidity", "%"),
        ("rainfall", "Rainfall", "mm"),
    ]:
        val = inputs[feat]
        bounds = profile.get(feat)
        if bounds:
            if bounds["min"] <= val <= bounds["max"]:
                reasons.append(
                    f"{label} ({val}{(' ' + unit) if unit else ''}) sits within the optimal {crop_name.title()} envelope ({bounds['min']}–{bounds['max']}{(' ' + unit) if unit else ''})."
                )
            else:
                reasons.append(
                    f"{label} ({val}{(' ' + unit) if unit else ''}) is near the {crop_name.title()} reference range ({bounds['min']}–{bounds['max']}{(' ' + unit) if unit else ''})."
                )
    if season and crop_name in SEASON_CROP_HINTS.get(season, set()):
        reasons.append(f"Well-suited for {season} season cultivation.")
    return reasons[:4]


def predict_crops(
    nitrogen: float,
    phosphorus: float,
    potassium: float,
    temperature: float,
    humidity: float,
    ph: float,
    rainfall: float,
    location: str | None = None,
    season: str | None = None,
) -> dict:
    model, metadata = load_crop_model()
    if model is None or metadata is None:
        return {
            "model_trained": False,
            "detail": "Crop recommendation model is not trained yet. Run `python ai_services/crop_recommendation/train.py` first.",
            "recommendations": [],
        }

    features = metadata["features"]
    inputs = {
        "N": float(nitrogen),
        "P": float(phosphorus),
        "K": float(potassium),
        "temperature": float(temperature),
        "humidity": float(humidity),
        "ph": float(ph),
        "rainfall": float(rainfall),
    }
    X_df = pd.DataFrame([[inputs[f] for f in features]], columns=features)
    probs = model.predict_proba(X_df)[0]
    classes = model.classes_

    ranked = sorted(zip(classes, probs), key=lambda x: x[1], reverse=True)[:3]
    profiles = metadata.get("crop_profiles", {})

    recommendations = []
    for crop_name, prob in ranked:
        recommendations.append(
            {
                "crop": crop_name.title(),
                "confidence_pct": round(float(prob) * 100.0, 2),
                "reasons": _explain_crop_fit(crop_name, inputs, profiles, season),
            }
        )

    # Soil suitability summary
    if 6.0 <= ph <= 7.5:
        ph_assessment = "Neutral and broadly suitable for most field and horticultural crops."
    elif ph < 6.0:
        ph_assessment = "Acidic soil; acid-tolerant crops or agricultural lime amendment recommended."
    else:
        ph_assessment = "Alkaline soil; organic matter/gypsum management recommended for micronutrient availability."

    suggestions = [
        "Verify micronutrient levels (Zinc, Boron, Iron) and soil Electrical Conductivity (EC) via a local Soil Health Card lab.",
        "Cross-check local irrigation availability against the crop's seasonal rainfall demand.",
    ]
    if location:
        suggestions.append(f"Confirm local market demand and mandi connectivity around {location} before sowing.")
    if season:
        suggestions.append(f"Align sowing window with regional {season} monsoon/irrigation forecasts.")

    return {
        "model_trained": True,
        "model_info": {
            "algorithm": metadata["model_type"],
            "dataset": metadata["dataset_path"],
            "dataset_rows": metadata["dataset_rows"],
            "test_accuracy": metadata["test_accuracy"],
            "cv_5fold_mean_accuracy": metadata["cv_5fold_mean_accuracy"],
            "trained_at": metadata["trained_at"],
        },
        "inputs": {**inputs, "location": location or "", "season": season or ""},
        "recommendations": recommendations,
        "soil_suitability": ph_assessment,
        "suggestions_for_further_analysis": suggestions,
    }


def recommend_fertilizer(
    nitrogen: float | None = None,
    phosphorus: float | None = None,
    potassium: float | None = None,
    ph: float | None = None,
    crop_name: str | None = None,
) -> dict:
    """
    Agronomic soil-nutrient & pH guidance grounded in ICAR / FAO Soil Health Card ranges.
    Never invents per-acre dosages; requests missing parameters when omitted.
    """
    missing = []
    if nitrogen is None:
        missing.append("nitrogen (N)")
    if phosphorus is None:
        missing.append("phosphorus (P)")
    if potassium is None:
        missing.append("potassium (K)")
    if ph is None:
        missing.append("soil pH")

    if missing:
        return {
            "complete": False,
            "missing_parameters": missing,
            "message": f"Please provide missing soil test values before fertilizer guidance can be completed: {', '.join(missing)}.",
            "guidance": [],
        }

    n, p, k, ph_val = float(nitrogen), float(phosphorus), float(potassium), float(ph)
    guidance = []

    # Nitrogen guidance (ICAR general soil status ranges)
    if n < 50:
        guidance.append({
            "parameter": "Nitrogen (N)",
            "status": "Low",
            "recommendation": "Prioritize nitrogen supplementation (e.g., split nitrogen applications, well-decomposed FYM/compost, or green manuring).",
            "why": f"Measured Nitrogen ({n} kg/ha) is below the general optimal threshold (>=50 kg/ha), which limits vegetative growth and chlorophyll synthesis.",
            "reference": "ICAR Soil Health Card & FAO Plant Nutrition Guidelines",
        })
    elif n > 120:
        guidance.append({
            "parameter": "Nitrogen (N)",
            "status": "High",
            "recommendation": "Avoid excess nitrogen fertilizer; use only maintenance split doses if the crop stage demands it.",
            "why": f"Measured Nitrogen ({n} kg/ha) is already high; excess N causes lodging, pest susceptibility, and nitrate leaching.",
            "reference": "ICAR Soil Health Card Guidelines",
        })
    else:
        guidance.append({
            "parameter": "Nitrogen (N)",
            "status": "Optimal",
            "recommendation": "Maintain balanced nitrogen scheduling aligned with vegetative and reproductive crop stages.",
            "why": f"Measured Nitrogen ({n} kg/ha) is within the balanced agronomic range (50–120 kg/ha).",
            "reference": "ICAR Soil Health Card Guidelines",
        })

    # Phosphorus guidance
    if p < 25:
        guidance.append({
            "parameter": "Phosphorus (P)",
            "status": "Low",
            "recommendation": "Apply basal phosphatic nutrition (such as SSP/DAP or rock phosphate with PSB biofertilizer) near the root zone at sowing.",
            "why": f"Measured Phosphorus ({p} kg/ha) is low (<25 kg/ha), which can restrict early root establishment and flowering.",
            "reference": "FAO Fertilizer & Plant Nutrition Bulletin",
        })
    elif p > 75:
        guidance.append({
            "parameter": "Phosphorus (P)",
            "status": "High",
            "recommendation": "Skip or minimize additional phosphatic fertilizer for this cycle.",
            "why": f"Measured Phosphorus ({p} kg/ha) is high (>75 kg/ha); excess phosphorus can lock up Zinc and Iron uptake.",
            "reference": "ICAR Nutrient Interaction Guidelines",
        })
    else:
        guidance.append({
            "parameter": "Phosphorus (P)",
            "status": "Optimal",
            "recommendation": "Standard crop-specific maintenance phosphorus management is sufficient.",
            "why": f"Measured Phosphorus ({p} kg/ha) is within the optimal 25–75 kg/ha range.",
            "reference": "ICAR Soil Health Card Guidelines",
        })

    # Potassium guidance
    if k < 25:
        guidance.append({
            "parameter": "Potassium (K)",
            "status": "Low",
            "recommendation": "Supplement potassium (e.g., MOP/SOP or potash-mobilizing biofertilizers) and incorporate crop residues.",
            "why": f"Measured Potassium ({k} kg/ha) is low (<25 kg/ha), reducing water-stress tolerance, disease resistance, and grain quality.",
            "reference": "FAO Potassium Management Reference",
        })
    elif k > 80:
        guidance.append({
            "parameter": "Potassium (K)",
            "status": "High",
            "recommendation": "Reduce or omit external potassic fertilizer in this season.",
            "why": f"Measured Potassium ({k} kg/ha) is already abundant (>80 kg/ha).",
            "reference": "ICAR Soil Health Card Guidelines",
        })
    else:
        guidance.append({
            "parameter": "Potassium (K)",
            "status": "Optimal",
            "recommendation": "Maintain potassium balance via organic residue recycling.",
            "why": f"Measured Potassium ({k} kg/ha) is within the optimal 25–80 kg/ha range.",
            "reference": "ICAR Soil Health Card Guidelines",
        })

    # Soil pH amendment guidance
    if ph_val < 5.5:
        guidance.append({
            "parameter": "Soil pH",
            "status": "Strongly Acidic",
            "recommendation": "Consider soil amendment with agricultural lime / dolomite based on a soil buffer-pH test before fertilizer application.",
            "why": f"pH {ph_val} is acidic (<5.5), which reduces Phosphorus availability and increases Aluminium/Manganese toxicity risk.",
            "reference": "FAO Acid Soil Management Reference",
        })
    elif ph_val > 8.2:
        guidance.append({
            "parameter": "Soil pH",
            "status": "Strongly Alkaline",
            "recommendation": "Incorporate organic matter/compost and evaluate gypsum requirement after testing soil ESP/EC.",
            "why": f"pH {ph_val} is alkaline (>8.2), limiting Iron, Zinc, and Phosphorus uptake.",
            "reference": "ICAR Salt-Affected Soil Reclamation Guide",
        })
    else:
        guidance.append({
            "parameter": "Soil pH",
            "status": "Favorable",
            "recommendation": "No chemical pH reclamation needed; preserve soil organic carbon.",
            "why": f"Soil pH ({ph_val}) supports healthy microbial activity and nutrient availability.",
            "reference": "ICAR / FAO Soil pH Reference",
        })

    return {
        "complete": True,
        "crop_name": crop_name or "General Field Crop",
        "inputs": {"nitrogen": n, "phosphorus": p, "potassium": k, "ph": ph_val},
        "guidance": guidance,
        "dosage_disclaimer": (
            "Exact fertilizer quantities (kg/acre) depend on crop variety, target yield, irrigation, and lab soil-test "
            "calibration. Consult your regional Krishi Vigyan Kendra (KVK) or State Soil Health Card dosage chart before application."
        ),
    }
