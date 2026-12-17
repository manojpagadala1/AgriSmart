from pathlib import Path
from django.conf import settings
from rest_framework import serializers
from .models import KnowledgeDocument

ALLOWED_DOC_EXTENSIONS = {".pdf", ".txt", ".md"}


class KnowledgeDocumentUploadSerializer(serializers.Serializer):
    title = serializers.CharField(required=False, allow_blank=True, max_length=200)
    file = serializers.FileField(required=True)

    def validate_file(self, doc_file):
        max_size = settings.MAX_UPLOAD_SIZE_BYTES
        if doc_file.size > max_size:
            raise serializers.ValidationError(
                f"Document exceeds maximum allowed size of {max_size // (1024 * 1024)} MB."
            )
        ext = Path(doc_file.name).suffix.lower()
        if ext not in ALLOWED_DOC_EXTENSIONS:
            raise serializers.ValidationError(
                f"Unsupported document format '{ext}'. Allowed: PDF, TXT, MD."
            )
        return doc_file


class KnowledgeDocumentSerializer(serializers.ModelSerializer):
    uploaded_by_username = serializers.CharField(
        source="uploaded_by.username", read_only=True, default=None
    )

    class Meta:
        model = KnowledgeDocument
        fields = (
            "id",
            "title",
            "file_type",
            "file_size_bytes",
            "chunk_count",
            "indexed_in_chroma",
            "uploaded_by_username",
            "created_at",
        )
