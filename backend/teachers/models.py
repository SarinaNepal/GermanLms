from django.db import models

# Create your models here.
from django.db import models
from account.models import User


class TeacherProfile(models.Model):

    # One teacher = one profile
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='teacher_profile'
    )

    bio = models.TextField(blank=True)
    experience_years = models.PositiveIntegerField(default=0)
    certifications = models.TextField(blank=True)  # comma separated or free text
    intro_video_url = models.URLField(blank=True)
    profile_picture = models.URLField(blank=True)
    hourly_rate = models.DecimalField(
        max_digits=6, decimal_places=2,
        null=True, blank=True
    )
    phone = models.CharField(max_length=20, blank=True)

    # Admin verifies teacher before they can teach
    is_verified = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'teacher_profiles'

    def __str__(self):
        return f"{self.user.full_name} ({'verified' if self.is_verified else 'unverified'})"