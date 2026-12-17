from django.conf import settings
from django.db import models


class KnowledgeDocument(models.Model):
    """Tracks agricultural PDF/TXT/MD documents indexed into ChromaDB for RAG."""

    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name="knowledge_docs"
    )
    title = models.CharField(max_length=200)
    file = models.FileField(upload_to="knowledge_docs/%Y/%m/")
    file_type = models.CharField(max_length=20)
    file_size_bytes = models.PositiveIntegerField(default=0)
    chunk_count = models.PositiveIntegerField(default=0)
    indexed_in_chroma = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.title} ({self.chunk_count} chunks)"
