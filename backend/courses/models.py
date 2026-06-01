from django.db import models

# Create your models here.
import uuid
from django.db import models
from account.models import User
from resources.models import Resource


class Course(models.Model):

    class CEFRLevel(models.TextChoices):
        A1 = 'A1', 'A1 - Beginner'
        A2 = 'A2', 'A2 - Elementary'
        B1 = 'B1', 'B1 - Intermediate'
        B2 = 'B2', 'B2 - Upper Intermediate'
        C1 = 'C1', 'C1 - Advanced'
        C2 = 'C2', 'C2 - Mastery'

    class Status(models.TextChoices):
        DRAFT = 'draft', 'Draft'
        PUBLISHED = 'published', 'Published'

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    # Teacher who created the course
    teacher = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='courses'
    )

    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    cefr_level = models.CharField(max_length=2, choices=CEFRLevel.choices)
    price = models.DecimalField(max_digits=6, decimal_places=2, default=0.00)
    thumbnail_url = models.URLField(blank=True)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.DRAFT)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'courses'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} ({self.cefr_level})"


class Lesson(models.Model):

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    course = models.ForeignKey(
        Course,
        on_delete=models.CASCADE,
        related_name='lessons'
    )

    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)

    # Order of lesson in the course — Lesson 1, 2, 3...
    order = models.PositiveIntegerField(default=1)

    # Video URL (YouTube, Vimeo, or Cloudinary)
    video_url = models.URLField(blank=True)

    # Text content for text-based lessons
    text_content = models.TextField(blank=True)

    # Resources attached to this lesson from the library
    resources = models.ManyToManyField(
        Resource,
        blank=True,
        related_name='lessons'
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'lessons'
        ordering = ['order']

    def __str__(self):
        return f"{self.course.title} — Lesson {self.order}: {self.title}"


class Enrollment(models.Model):

    class Status(models.TextChoices):
        ACTIVE = 'active', 'Active'
        COMPLETED = 'completed', 'Completed'
        DROPPED = 'dropped', 'Dropped'

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    student = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='enrollments'
    )
    course = models.ForeignKey(
        Course,
        on_delete=models.CASCADE,
        related_name='enrollments'
    )

    status = models.CharField(max_length=10, choices=Status.choices, default=Status.ACTIVE)
    enrolled_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'enrollments'
        # One student can only enroll once per course
        unique_together = ['student', 'course']

    def __str__(self):
        return f"{self.student.full_name} → {self.course.title}"


class Certificate(models.Model):

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    student = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='certificates'
    )
    course = models.ForeignKey(
        Course,
        on_delete=models.CASCADE,
        related_name='certificates'
    )
    enrollment = models.OneToOneField(
        Enrollment,
        on_delete=models.CASCADE,
        related_name='certificate'
    )

    issued_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'certificates'

    def __str__(self):
        return f"Certificate: {self.student.full_name} — {self.course.title}"