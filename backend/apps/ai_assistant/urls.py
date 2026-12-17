from django.urls import path
from .views import (
    AssistantChatView,
    AssistantStatusView,
    ChatSessionDetailView,
    ChatSessionListView,
)

urlpatterns = [
    path("status/", AssistantStatusView.as_view(), name="assistant-status"),
    path("sessions/", ChatSessionListView.as_view(), name="assistant-sessions"),
    path("sessions/<int:pk>/", ChatSessionDetailView.as_view(), name="assistant-session-detail"),
    path("chat/", AssistantChatView.as_view(), name="assistant-chat"),
]
