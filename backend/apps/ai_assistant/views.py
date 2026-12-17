from drf_spectacular.utils import extend_schema
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from ai_services.llm.assistant import generate_assistant_reply, get_llm_status
from ai_services.rag.pipeline import query_rag_assistant
from apps.accounts.permissions import IsOwnerOrAdmin
from .context_builder import build_farmer_context
from .models import ChatMessage, ChatSession
from .serializers import ChatSessionSerializer


class AssistantStatusView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(responses={200: dict})
    def get(self, request):
        return Response(get_llm_status())


class ChatSessionListView(generics.ListCreateAPIView):
    serializer_class = ChatSessionSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return ChatSession.objects.filter(user=self.request.user).prefetch_related("messages")

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class ChatSessionDetailView(generics.RetrieveDestroyAPIView):
    serializer_class = ChatSessionSerializer
    permission_classes = [permissions.IsAuthenticated, IsOwnerOrAdmin]
    queryset = ChatSession.objects.prefetch_related("messages")


class AssistantChatView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(request=dict, responses={200: dict})
    def post(self, request):
        message = (request.data.get("message") or "").strip()
        language = request.data.get("language") or request.user.preferred_language or "en"
        session_id = request.data.get("session_id")
        use_rag = bool(request.data.get("use_rag", False))
        include_context = bool(request.data.get("include_farm_context", True))

        if not message:
            return Response({"detail": "Message text is required."}, status=status.HTTP_400_BAD_REQUEST)
        if language not in ("en", "te"):
            language = "en"

        if session_id:
            session = ChatSession.objects.filter(id=session_id, user=request.user).first()
            if not session:
                return Response({"detail": "Chat session not found."}, status=status.HTTP_404_NOT_FOUND)
        else:
            title = message[:60] + ("..." if len(message) > 60 else "")
            session = ChatSession.objects.create(user=request.user, title=title, language=language)

        history = [
            {"role": m.role, "content": m.content}
            for m in session.messages.all().order_by("created_at")
        ]

        farm_context = build_farmer_context(request.user) if include_context else ""

        try:
            if use_rag:
                result = query_rag_assistant(
                    question=message,
                    language=language,
                    farm_context=farm_context,
                    history=history,
                )
                if not result.get("llm_configured"):
                    return Response(
                        {
                            "configured": False,
                            "session_id": session.id,
                            "detail": result["detail"],
                            "sources": result.get("sources", []),
                            "provider": result.get("provider"),
                        },
                        status=status.HTTP_503_SERVICE_UNAVAILABLE,
                    )
                answer = result["answer"]
                sources = result.get("sources", [])
                provider = result.get("provider", "")
            else:
                result = generate_assistant_reply(
                    question=message,
                    language=language,
                    farm_context=farm_context,
                    history=history,
                )
                if not result.get("configured"):
                    return Response(
                        {
                            "configured": False,
                            "session_id": session.id,
                            "detail": result["error"],
                            "provider": result.get("provider"),
                        },
                        status=status.HTTP_503_SERVICE_UNAVAILABLE,
                    )
                answer = result["answer"]
                sources = []
                provider = result.get("provider", "")
        except Exception as exc:
            return Response(
                {
                    "configured": True,
                    "detail": f"LLM provider request failed: {str(exc)}",
                },
                status=status.HTTP_502_BAD_GATEWAY,
            )

        user_msg = ChatMessage.objects.create(
            session=session, role="user", content=message, language=language
        )
        assistant_msg = ChatMessage.objects.create(
            session=session,
            role="assistant",
            content=answer,
            language=language,
            sources=sources,
            provider=provider,
        )
        session.language = language
        session.save(update_fields=["language", "updated_at"])

        return Response(
            {
                "configured": True,
                "session": ChatSessionSerializer(session).data,
                "user_message_id": user_msg.id,
                "assistant_message": {
                    "id": assistant_msg.id,
                    "role": "assistant",
                    "content": answer,
                    "language": language,
                    "sources": sources,
                    "provider": provider,
                },
                "farm_context_used": bool(farm_context),
            }
        )
