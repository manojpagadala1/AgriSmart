from pathlib import Path
from django.conf import settings
from PIL import Image, UnidentifiedImageError
from rest_framework import serializers
from .models import DiseasePrediction

ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}


class DiseaseUploadSerializer(serializers.Serializer):
    image = serializers.ImageField(required=True)
    crop = serializers.IntegerField(required=False, allow_null=True)
    crop_label = serializers.CharField(required=False, allow_blank=True, max_length=120)
    notes = serializers.CharField(required=False, allow_blank=True)

    def validate_image(self, image_file):
        max_size = settings.MAX_UPLOAD_SIZE_BYTES
        if image_file.size > max_size:
            raise serializers.ValidationError(
                f"Image exceeds maximum allowed size of {max_size // (1024 * 1024)} MB."
            )
        ext = Path(image_file.name).suffix.lower()
        if ext not in ALLOWED_EXTENSIONS:
            raise serializers.ValidationError(
                f"Unsupported image format '{ext}'. Allowed: {', '.join(sorted(ALLOWED_EXTENSIONS))}."
            )
        try:
            pos = image_file.tell()
            img = Image.open(image_file)
            img.verify()
            image_file.seek(pos)
        except (UnidentifiedImageError, Exception):
            raise serializers.ValidationError("Uploaded file is not a valid image.")
        return image_file


class DiseasePredictionSerializer(serializers.ModelSerializer):
    image_url = serializers.SerializerMethodField()
    username = serializers.CharField(source="user.username", read_only=True)

    class Meta:
        model = DiseasePrediction
        fields = (
            "id",
            "user",
            "username",
            "crop",
            "crop_label",
            "image_url",
            "predicted_condition",
            "confidence_pct",
            "is_trained_model",
            "model_status",
            "opencv_metrics",
            "care_guidance",
            "notes",
            "created_at",
        )

    def get_image_url(self, obj) -> str | None:
        request = self.context.get("request")
        if obj.image and hasattr(obj.image, "url"):
            return request.build_absolute_uri(obj.image.url) if request else obj.image.url
        return None
