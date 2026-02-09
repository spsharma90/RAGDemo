from django.urls import path
from .views import KnowledgeBaseUploadView, ChatView

urlpatterns = [
    path("upload/", KnowledgeBaseUploadView.as_view(), name="rag-upload"),
    path("", ChatView.as_view(), name="rag-chat"),
]
