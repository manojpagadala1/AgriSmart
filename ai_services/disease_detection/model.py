"""
Plant Leaf Disease Detection Pipeline using OpenCV preprocessing and PyTorch CNN.

Honesty & Safety Guarantee:
- If trained weights (`weights/plant_disease_model.pth`) are not present, this module
  explicitly marks `is_trained_model = False` and `model_status = "demo_untrained"`,
  performs real OpenCV HSV/CLAHE visual leaf inspection, and NEVER pretends the result
  is a verified disease diagnosis.
"""
import json
from pathlib import Path
import cv2
import numpy as np

from .constants import MODEL_IMAGE_SIZE

BASE_DIR = Path(__file__).resolve().parent
WEIGHTS_PATH = BASE_DIR / "weights" / "plant_disease_model.pth"
CLASSES_PATH = BASE_DIR / "weights" / "class_names.json"

DEFAULT_PLANTVILLAGE_CLASSES = [
    "Healthy Leaf",
    "Early Blight",
    "Late Blight",
    "Leaf Mold",
    "Septoria Leaf Spot",
    "Bacterial Spot",
    "Powdery Mildew",
]


def build_mobilenet_classifier(num_classes: int):
    import torch.nn as nn
    from torchvision import models

    model = models.mobilenet_v2(weights=None)
    in_features = model.classifier[1].in_features
    model.classifier[1] = nn.Linear(in_features, num_classes)
    return model


def preprocess_leaf_image_cv2(image_path: str | Path) -> dict:
    """Validate, resize with OpenCV, and extract HSV visual leaf metrics."""
    img_bgr = cv2.imread(str(image_path))
    if img_bgr is None:
        raise ValueError("Unable to decode image file with OpenCV. Upload a valid JPG, PNG, or WEBP image.")

    height, width = img_bgr.shape[:2]
    if height < 32 or width < 32:
        raise ValueError("Image resolution is too small (minimum 32x32 pixels required).")

    # Resize to standard CNN input dimension (224x224)
    resized_bgr = cv2.resize(img_bgr, (224, 224), interpolation=cv2.INTER_LINEAR)

    classifier_bgr = cv2.resize(
        img_bgr,
        (MODEL_IMAGE_SIZE, MODEL_IMAGE_SIZE),
        interpolation=cv2.INTER_LINEAR,
    )
    classifier_rgb = cv2.cvtColor(classifier_bgr, cv2.COLOR_BGR2RGB)

    # Compute HSV color segmentation statistics for visual leaf health inspection
    hsv = cv2.cvtColor(resized_bgr, cv2.COLOR_BGR2HSV)
    total_pixels = float(224 * 224)

    green_mask = cv2.inRange(hsv, np.array([30, 35, 30]), np.array([90, 255, 255]))
    yellow_mask = cv2.inRange(hsv, np.array([15, 40, 40]), np.array([30, 255, 255]))
    brown_mask = cv2.inRange(hsv, np.array([5, 40, 20]), np.array([15, 255, 190]))

    green_ratio = round(float(np.count_nonzero(green_mask)) / total_pixels * 100.0, 2)
    yellow_ratio = round(float(np.count_nonzero(yellow_mask)) / total_pixels * 100.0, 2)
    brown_ratio = round(float(np.count_nonzero(brown_mask)) / total_pixels * 100.0, 2)

    gray = cv2.cvtColor(resized_bgr, cv2.COLOR_BGR2GRAY)
    sharpness = round(float(cv2.Laplacian(gray, cv2.CV_64F).var()), 2)

    return {
        "rgb_array": classifier_rgb,
        "original_dimensions": f"{width}x{height}",
        "preprocessed_dimensions": f"{MODEL_IMAGE_SIZE}x{MODEL_IMAGE_SIZE}",
        "cv2_metrics": {
            "healthy_green_pct": green_ratio,
            "yellow_chlorosis_pct": yellow_ratio,
            "brown_necrotic_pct": brown_ratio,
            "laplacian_sharpness": sharpness,
        },
    }


def _care_guidance_for_condition(condition_name: str, is_trained: bool) -> list[str]:
    if not is_trained:
        return [
            "This result is from OpenCV visual color/spot screening ONLY because no trained PyTorch disease checkpoint is loaded.",
            "Inspect the underside of affected leaves for fungal spores, aphids, or mites in daylight.",
            "Isolate severely spotted leaves and avoid overhead watering during humid evenings.",
            "Consult a local agricultural extension officer (KVK) before applying chemical fungicides or bactericides.",
        ]

    lower = condition_name.lower()
    if "healthy" in lower:
        return [
            "Foliage appears visually healthy; maintain balanced irrigation and preventive field scouting.",
            "Keep field margins weed-free to prevent pest reservoirs.",
        ]
    if "blight" in lower or "mold" in lower or "mildew" in lower or "spot" in lower:
        return [
            "Remove heavily infected lower leaves carefully to reduce inoculum spread.",
            "Improve canopy airflow and avoid evening overhead irrigation.",
            "Verify the diagnosis with a local agronomist before selecting a targeted bio-fungicide or approved treatment.",
        ]
    return [
        "Monitor progression over 48–72 hours across multiple plants in the plot.",
        "Consult a regional plant pathology specialist for lab confirmation prior to chemical intervention.",
    ]


def analyze_leaf_image(image_path: str | Path) -> dict:
    prep = preprocess_leaf_image_cv2(image_path)
    metrics = prep["cv2_metrics"]

    has_weights = WEIGHTS_PATH.exists() and CLASSES_PATH.exists()
    torch_available = False
    try:
        import torch  # noqa: F401
        torch_available = True
    except ImportError:
        torch_available = False

    if has_weights and torch_available:
        import torch

        class_names = json.loads(CLASSES_PATH.read_text(encoding="utf-8"))
        model = build_mobilenet_classifier(len(class_names))
        state_dict = torch.load(WEIGHTS_PATH, map_location="cpu")
        model.load_state_dict(state_dict)
        model.eval()

        rgb = prep["rgb_array"].astype(np.float32) / 255.0
        mean = np.array([0.485, 0.456, 0.406], dtype=np.float32)
        std = np.array([0.229, 0.224, 0.225], dtype=np.float32)
        norm = (rgb - mean) / std
        tensor = torch.from_numpy(norm).permute(2, 0, 1).unsqueeze(0)

        with torch.no_grad():
            logits = model(tensor)
            probs = torch.softmax(logits, dim=1)[0].numpy()

        top_indices = np.argsort(probs)[::-1][:3]
        top_predictions = [
            {
                "label": class_names[idx],
                "confidence_pct": round(float(probs[idx]) * 100.0, 2),
            }
            for idx in top_indices
        ]
        primary = top_predictions[0]

        return {
            "is_trained_model": True,
            "model_status": "trained",
            "model_architecture": "PyTorch MobileNetV2 PlantVillage classifier",
            "predicted_condition": primary["label"],
            "confidence_pct": primary["confidence_pct"],
            "top_predictions": top_predictions,
            "opencv_preprocessing": {
                "original_dimensions": prep["original_dimensions"],
                "preprocessed_dimensions": prep["preprocessed_dimensions"],
                **metrics,
            },
            "care_guidance": _care_guidance_for_condition(primary["label"], is_trained=True),
            "disclaimer": (
                "AI screening aids early scouting and is not a substitute for laboratory plant pathology diagnosis."
            ),
        }

    # Untrained Demo / OpenCV Visual Screening Fallback (Honest & Transparent)
    yellow_plus_brown = metrics["yellow_chlorosis_pct"] + metrics["brown_necrotic_pct"]
    if metrics["healthy_green_pct"] >= 45.0 and yellow_plus_brown < 12.0:
        visual_note = "Demo Screening: Predominantly Green Foliage (No Trained Model)"
    elif metrics["brown_necrotic_pct"] >= 12.0:
        visual_note = "Demo Screening: Elevated Brown/Necrotic Regions Detected (No Trained Model)"
    elif metrics["yellow_chlorosis_pct"] >= 15.0:
        visual_note = "Demo Screening: Elevated Yellowing/Chlorosis Detected (No Trained Model)"
    else:
        visual_note = "Demo Screening: Mixed Visual Leaf Tone (No Trained Model)"

    return {
        "is_trained_model": False,
        "model_status": "demo_untrained",
        "model_architecture": (
            f"OpenCV Visual Analyzer (PyTorch MobileNetV2 {'installed' if torch_available else 'not installed'}, "
            "no trained PlantVillage weights loaded)"
        ),
        "predicted_condition": visual_note,
        "confidence_pct": None,
        "top_predictions": [],
        "opencv_preprocessing": {
            "original_dimensions": prep["original_dimensions"],
            "preprocessed_dimensions": prep["preprocessed_dimensions"],
            **metrics,
        },
        "care_guidance": _care_guidance_for_condition(visual_note, is_trained=False),
        "disclaimer": (
            "IMPORTANT: The PyTorch plant disease CNN is currently in DEMO / UNTRAINED mode because no trained "
            "PlantVillage weights file (ai_services/disease_detection/weights/plant_disease_model.pth) is present. "
            "Do NOT treat this visual OpenCV inspection as a verified disease diagnosis."
        ),
    }
