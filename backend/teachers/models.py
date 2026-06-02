import uuid
from django.db import models
from account.models import User


class TeacherProfile(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='teacher_profile'
    )
    bio = models.TextField(blank=True)
    experience_years = models.PositiveIntegerField(default=0)
    certifications = models.TextField(blank=True)
    intro_video_url = models.URLField(blank=True)
    profile_picture = models.URLField(blank=True)
    hourly_rate = models.DecimalField(
        max_digits=6, decimal_places=2,
        null=True, blank=True
    )
    phone = models.CharField(max_length=20, blank=True)
    is_verified = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'teacher_profiles'

    def __str__(self):
        return f"{self.user.full_name} ({'verified' if self.is_verified else 'unverified'})"