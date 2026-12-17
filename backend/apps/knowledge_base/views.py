from pathlib import Path
from django.conf import settings
from django.core.files import File
from drf_spectacular.utils import extend_schema
from rest_framework import permissions, status
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.response import Response
from rest_framework.views import APIView

from ai_services.llm.assistant import get_llm_status
from ai_services.rag.pipeline import (
    delete_document_from_chroma,
    ingest_document_to_chroma,
    query_rag_assistant,
    search_knowledge_base,
)
from apps.ai_assistant.context_builder import build_farmer_context
from .models import KnowledgeDocument
from .serializers import KnowledgeDocumentSerializer, KnowledgeDocumentUploadSerializer


class KnowledgeDocumentListCreateView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser]
    serializer_class = KnowledgeDocumentUploadSerializer

    @extend_schema(responses={200: dict})
    def get(self, request):
        docs = KnowledgeDocument.objects.select_related("uploaded_by").all()
        return Response(
            {
                "llm_status": get_llm_status(),
                "documents": KnowledgeDocumentSerializer(docs, many=True).data,
            }
        )

    def post(self, request):
        serializer = KnowledgeDocumentUploadSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        uploaded_file = serializer.validated_data["file"]
        title = (serializer.validated_data.get("title") or "").strip() or Path(uploaded_file.name).stem
        ext = Path(uploaded_file.name).suffix.lower().lstrip(".")

        doc = KnowledgeDocument.objects.create(
            uploaded_by=request.user,
            title=title,
            file=uploaded_file,
            file_type=ext,
            file_size_bytes=uploaded_file.size,
        )

        try:
            chunks = ingest_document_to_chroma(doc.file.path, doc.id, doc.title)
        except Exception as exc:
            doc.delete()
            return Response(
                {"detail": f"Failed to index document into ChromaDB: {str(exc)}"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        doc.chunk_count = chunks
        doc.indexed_in_chroma = True
        doc.save(update_fields=["chunk_count", "indexed_in_chroma"])
        return Response(KnowledgeDocumentSerializer(doc).data, status=status.HTTP_201_CREATED)


class KnowledgeDocumentDeleteView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(responses={204: None})
    def delete(self, request, pk):
        doc = KnowledgeDocument.objects.filter(id=pk).first()
        if not doc:
            return Response({"detail": "Document not found."}, status=status.HTTP_404_NOT_FOUND)
        if not request.user.is_admin_role and doc.uploaded_by_id != request.user.id:
            return Response(
                {"detail": "You can only delete documents you uploaded."},
                status=status.HTTP_403_FORBIDDEN,
            )
        try:
            delete_document_from_chroma(doc.id)
        except Exception:
            pass
        doc.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class SeedDefaultKnowledgeView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(request=None, responses={200: dict})
    def post(self, request):
        kb_dir = Path(settings.PROJECT_ROOT) / "knowledge_base"
        if not kb_dir.exists():
            return Response({"indexed": 0, "detail": "No default knowledge_base directory found."})

        indexed = []
        for txt_path in sorted(kb_dir.glob("*.txt")):
            title = txt_path.stem.replace("_", " ")
            if KnowledgeDocument.objects.filter(title=title, indexed_in_chroma=True).exists():
                continue
            with txt_path.open("rb") as fh:
                doc = KnowledgeDocument.objects.create(
                    uploaded_by=request.user,
                    title=title,
                    file=File(fh, name=txt_path.name),
                    file_type="txt",
                    file_size_bytes=txt_path.stat().st_size,
                )
            chunks = ingest_document_to_chroma(doc.file.path, doc.id, doc.title)
            doc.chunk_count = chunks
            doc.indexed_in_chroma = True
            doc.save(update_fields=["chunk_count", "indexed_in_chroma"])
            indexed.append(doc.title)

        return Response({"indexed_count": len(indexed), "indexed_titles": indexed})


class KnowledgeSearchView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(request=dict, responses={200: dict})
    def post(self, request):
        query = (request.data.get("query") or "").strip()
        top_k = int(request.data.get("top_k", 4))
        if not query:
            return Response({"detail": "Search query is required."}, status=status.HTTP_400_BAD_REQUEST)
        try:
            results = search_knowledge_base(query, top_k=max(1, min(10, top_k)))
        except Exception as exc:
            return Response(
                {"detail": f"ChromaDB semantic search failed: {str(exc)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )
        return Response({"query": query, "results": results})


class KnowledgeAskRAGView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(request=dict, responses={200: dict})
    def post(self, request):
        question = (request.data.get("question") or "").strip()
        language = request.data.get("language") or request.user.preferred_language or "en"
        if not question:
            return Response({"detail": "Question is required."}, status=status.HTTP_400_BAD_REQUEST)

        farm_context = build_farmer_context(request.user)
        try:
            result = query_rag_assistant(
                question=question,
                language=language if language in ("en", "te") else "en",
                farm_context=farm_context,
            )
        except Exception as exc:
            return Response(
                {"detail": f"RAG pipeline failed: {str(exc)}"},
                status=status.HTTP_502_BAD_GATEWAY,
            )
        return Response(result)
