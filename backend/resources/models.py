from django.db import models

# Create your models here.
import uuid
from django.db import models
from account.models import User


class Resource(models.Model):

    class ResourceType(models.TextChoices):
        PDF = 'pdf', 'PDF Notes'
        TEXT = 'text', 'Text Notes'
        AUDIO = 'audio', 'Audio File'
        IMAGE = 'image', 'Image / Diagram'
        VOCABULARY = 'vocabulary', 'Vocabulary List'
        PRACTICE_TEST = 'practice_test', 'Practice Test'

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    # Who uploaded this resource
    uploaded_by = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='resources'
    )

    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    resource_type = models.CharField(max_length=20, choices=ResourceType.choices)

    # Cloudinary public_id — used to manage/delete file on Cloudinary
    cloudinary_public_id = models.CharField(max_length=255, blank=True)

    # Full URL to access the file
    file_url = models.URLField(max_length=500, blank=True)

    # For text notes and vocabulary lists — store content directly in DB
    text_content = models.TextField(blank=True)

    # CEFR level this resource targets
    cefr_level = models.CharField(max_length=2, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'resources'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} ({self.resource_type})"