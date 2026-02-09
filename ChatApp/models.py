from django.db import models
from django.contrib.auth.models import User

class KnowledgeSource(models.Model):
    file = models.FileField(upload_to="knowledge/")
    uploaded_by = models.ForeignKey(
        User, null=True, blank=True, on_delete=models.SET_NULL
    )
    uploaded_at = models.DateTimeField(auto_now_add=True)
    source_name = models.CharField(max_length=255)

    def __str__(self):
        return self.source_name
