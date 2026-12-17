from django.urls import path
from .views import (
    KnowledgeAskRAGView,
    KnowledgeDocumentDeleteView,
    KnowledgeDocumentListCreateView,
    KnowledgeSearchView,
    SeedDefaultKnowledgeView,
)

urlpatterns = [
    path("documents/", KnowledgeDocumentListCreateView.as_view(), name="kb-documents"),
    path("documents/<int:pk>/", KnowledgeDocumentDeleteView.as_view(), name="kb-document-delete"),
    path("seed-defaults/", SeedDefaultKnowledgeView.as_view(), name="kb-seed-defaults"),
    path("search/", KnowledgeSearchView.as_view(), name="kb-search"),
    path("ask/", KnowledgeAskRAGView.as_view(), name="kb-ask"),
]
