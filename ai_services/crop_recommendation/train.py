"""
Trains and evaluates the Scikit-learn RandomForest crop recommendation model
on `datasets/crop_recommendation_dataset.csv` and persists real evaluation metrics.
"""
import json
from datetime import datetime, timezone
from pathlib import Path
import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report, f1_score
from sklearn.model_selection import StratifiedKFold, cross_val_score, train_test_split

BASE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = BASE_DIR.parent.parent
DATASET_PATH = PROJECT_ROOT / "datasets" / "crop_recommendation_dataset.csv"
MODEL_PATH = BASE_DIR / "crop_model.joblib"
METADATA_PATH = BASE_DIR / "model_metadata.json"

FEATURES = ["N", "P", "K", "temperature", "humidity", "ph", "rainfall"]


def train_and_evaluate() -> dict:
    if not DATASET_PATH.exists():
        from datasets.generate_crop_dataset import generate_dataset
        generate_dataset(DATASET_PATH)

    df = pd.read_csv(DATASET_PATH)
    X = df[FEATURES]
    y = df["label"]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    model = RandomForestClassifier(
        n_estimators=150,
        max_depth=16,
        min_samples_split=3,
        random_state=42,
        n_jobs=-1,
    )
    model.fit(X_train, y_train)

    y_pred = model.predict(X_test)
    test_accuracy = float(accuracy_score(y_test, y_pred))
    macro_f1 = float(f1_score(y_test, y_pred, average="macro"))

    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    cv_scores = cross_val_score(model, X, y, cv=cv, scoring="accuracy")

    # Compute per-crop feature summaries for transparent explainability
    crop_profiles = {}
    for label, group in df.groupby("label"):
        crop_profiles[label] = {
            feat: {
                "min": round(float(group[feat].min()), 2),
                "mean": round(float(group[feat].mean()), 2),
                "max": round(float(group[feat].max()), 2),
            }
            for feat in FEATURES
        }

    feature_importances = {
        feat: round(float(imp), 4)
        for feat, imp in zip(FEATURES, model.feature_importances_)
    }

    metadata = {
        "model_type": "RandomForestClassifier (scikit-learn)",
        "dataset_path": "datasets/crop_recommendation_dataset.csv",
        "dataset_rows": int(len(df)),
        "train_rows": int(len(X_train)),
        "test_rows": int(len(X_test)),
        "classes": list(model.classes_),
        "features": FEATURES,
        "test_accuracy": round(test_accuracy, 4),
        "macro_f1": round(macro_f1, 4),
        "cv_5fold_mean_accuracy": round(float(cv_scores.mean()), 4),
        "cv_5fold_std": round(float(cv_scores.std()), 4),
        "feature_importances": feature_importances,
        "crop_profiles": crop_profiles,
        "classification_report": classification_report(y_test, y_pred, output_dict=True),
        "trained_at": datetime.now(timezone.utc).isoformat(),
    }

    joblib.dump(model, MODEL_PATH)
    METADATA_PATH.write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    return metadata


if __name__ == "__main__":
    import sys
    if str(PROJECT_ROOT) not in sys.path:
        sys.path.insert(0, str(PROJECT_ROOT))
    meta = train_and_evaluate()
    print(
        f"Model trained successfully on {meta['dataset_rows']} rows. "
        f"Test accuracy: {meta['test_accuracy']:.4f}, 5-fold CV: {meta['cv_5fold_mean_accuracy']:.4f}"
    )
