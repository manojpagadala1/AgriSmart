from django.contrib import admin
from .models import KnowledgeDocument


@admin.register(KnowledgeDocument)
class KnowledgeDocumentAdmin(admin.ModelAdmin):
    list_display = ("title", "file_type", "chunk_count", "indexed_in_chroma", "uploaded_by", "created_at")
