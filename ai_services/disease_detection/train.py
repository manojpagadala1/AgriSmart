"""
PyTorch Training Script for Plant Disease Detection (MobileNetV2 Transfer Learning).

Usage:
1. Download a labelled leaf dataset (e.g., PlantVillage) organized as:
     dataset_dir/
       train/<class_name>/*.jpg
       val/<class_name>/*.jpg
2. Run:
     python ai_services/disease_detection/train.py --data-dir path/to/dataset_dir --epochs 10
3. Trained weights and class names will be saved to:
     ai_services/disease_detection/weights/plant_disease_model.pth
     ai_services/disease_detection/weights/class_names.json
"""
import argparse
import json
import os
import random
from pathlib import Path
import torch
import torch.nn as nn
from torch.utils.data import DataLoader, Subset
from torchvision import datasets, models, transforms

if __package__:
    from .constants import MODEL_IMAGE_SIZE
else:
    from constants import MODEL_IMAGE_SIZE

BASE_DIR = Path(__file__).resolve().parent
WEIGHTS_DIR = BASE_DIR / "weights"


def _balanced_subset(dataset, max_per_class, seed):
    if max_per_class is None:
        return dataset
    if max_per_class < 1:
        raise ValueError("The per-class sample limit must be at least 1.")

    indices_by_class = {}
    for index, class_index in enumerate(dataset.targets):
        indices_by_class.setdefault(class_index, []).append(index)

    rng = random.Random(seed)
    selected_indices = []
    for class_index in sorted(indices_by_class):
        class_indices = indices_by_class[class_index]
        rng.shuffle(class_indices)
        selected_indices.extend(class_indices[:max_per_class])

    return Subset(dataset, sorted(selected_indices))


def train(
    data_dir: Path,
    epochs: int = 10,
    batch_size: int = 32,
    lr: float = 1e-3,
    max_train_per_class=None,
    max_val_per_class=None,
    freeze_backbone: bool = False,
    seed: int = 42,
    min_validation_accuracy: float = 0.80,
):
    if epochs < 1 or batch_size < 1:
        raise ValueError("Epochs and batch size must be at least 1.")
    if not 0.0 <= min_validation_accuracy <= 1.0:
        raise ValueError("Minimum validation accuracy must be between 0 and 1.")

    WEIGHTS_DIR.mkdir(parents=True, exist_ok=True)
    candidate_weights = WEIGHTS_DIR / ".plant_disease_model.candidate.pth"
    if candidate_weights.exists():
        candidate_weights.unlink()

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    num_workers = 2 if device.type == "cuda" else 0
    if device.type == "cpu":
        torch.set_num_threads(min(2, os.cpu_count() or 1))
    random.seed(seed)
    torch.manual_seed(seed)

    train_tfms = transforms.Compose([
        transforms.Resize((MODEL_IMAGE_SIZE, MODEL_IMAGE_SIZE)),
        transforms.RandomHorizontalFlip(),
        transforms.RandomRotation(15),
        transforms.ToTensor(),
        transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
    ])
    val_tfms = transforms.Compose([
        transforms.Resize((MODEL_IMAGE_SIZE, MODEL_IMAGE_SIZE)),
        transforms.ToTensor(),
        transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
    ])

    train_ds = datasets.ImageFolder(data_dir / "train", transform=train_tfms)
    val_ds = datasets.ImageFolder(data_dir / "val", transform=val_tfms)
    if not train_ds.classes or train_ds.classes != val_ds.classes:
        raise ValueError("Training and validation folders must contain the same disease classes.")

    train_subset = _balanced_subset(train_ds, max_train_per_class, seed)
    val_subset = _balanced_subset(val_ds, max_val_per_class, seed + 1)
    print(
        f"Training on {len(train_subset)} images and validating on {len(val_subset)} "
        f"images across {len(train_ds.classes)} classes."
    )
    train_loader = DataLoader(train_subset, batch_size=batch_size, shuffle=True, num_workers=num_workers)
    val_loader = DataLoader(val_subset, batch_size=batch_size, shuffle=False, num_workers=num_workers)

    model = models.mobilenet_v2(weights=models.MobileNet_V2_Weights.DEFAULT)
    model.classifier[1] = nn.Linear(model.classifier[1].in_features, len(train_ds.classes))
    if freeze_backbone:
        for parameter in model.features.parameters():
            parameter.requires_grad = False
    model = model.to(device)

    criterion = nn.CrossEntropyLoss()
    optimizer = torch.optim.AdamW(
        (parameter for parameter in model.parameters() if parameter.requires_grad),
        lr=lr,
    )

    best_acc = 0.0
    for epoch in range(1, epochs + 1):
        model.train()
        if freeze_backbone:
            model.features.eval()
        for images, labels in train_loader:
            images, labels = images.to(device), labels.to(device)
            optimizer.zero_grad()
            loss = criterion(model(images), labels)
            loss.backward()
            optimizer.step()

        model.eval()
        correct, total = 0, 0
        with torch.no_grad():
            for images, labels in val_loader:
                images, labels = images.to(device), labels.to(device)
                preds = model(images).argmax(dim=1)
                correct += int((preds == labels).sum().item())
                total += labels.size(0)

        val_acc = correct / max(1, total)
        print(f"Epoch {epoch}/{epochs} - Validation Accuracy: {val_acc:.4f}")
        if val_acc > best_acc:
            best_acc = val_acc
            if best_acc >= min_validation_accuracy:
                torch.save(model.state_dict(), candidate_weights)

    if best_acc >= min_validation_accuracy and candidate_weights.exists():
        candidate_weights.replace(WEIGHTS_DIR / "plant_disease_model.pth")
        (WEIGHTS_DIR / "class_names.json").write_text(
            json.dumps(train_ds.classes, indent=2), encoding="utf-8"
        )
        print(f"Training complete. Best validation accuracy: {best_acc:.4f}. Model weights saved.")
    else:
        if candidate_weights.exists():
            candidate_weights.unlink()
        print(
            f"Training complete. Best validation accuracy: {best_acc:.4f}, below the "
            f"{min_validation_accuracy:.4f} minimum. No new model weights saved."
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-dir", type=Path, required=True)
    parser.add_argument("--epochs", type=int, default=10)
    parser.add_argument("--batch-size", type=int, default=32)
    parser.add_argument("--max-train-per-class", type=int)
    parser.add_argument("--max-val-per-class", type=int)
    parser.add_argument("--freeze-backbone", action="store_true")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--min-validation-accuracy", type=float, default=0.80)
    args = parser.parse_args()
    train(
        args.data_dir,
        epochs=args.epochs,
        batch_size=args.batch_size,
        max_train_per_class=args.max_train_per_class,
        max_val_per_class=args.max_val_per_class,
        freeze_backbone=args.freeze_backbone,
        seed=args.seed,
        min_validation_accuracy=args.min_validation_accuracy,
    )
