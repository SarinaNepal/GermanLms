from django.db import models

# Create your models here.
from django.db import models
from account.models import User


class StudentProfile(models.Model):

    # CEFR levels — A1 is beginner, C2 is mastery
    class CEFRLevel(models.TextChoices):
        A1 = 'A1', 'A1 - Beginner'
        A2 = 'A2', 'A2 - Elementary'
        B1 = 'B1', 'B1 - Intermediate'
        B2 = 'B2', 'B2 - Upper Intermediate'
        C1 = 'C1', 'C1 - Advanced'
        C2 = 'C2', 'C2 - Mastery'

    # One student = one profile
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='student_profile'
    )

    bio = models.TextField(blank=True)
    cefr_level = models.CharField(
        max_length=2,
        choices=CEFRLevel.choices,
        default=CEFRLevel.A1
    )
    profile_picture = models.URLField(blank=True)
    date_of_birth = models.DateField(null=True, blank=True)
    phone = models.CharField(max_length=20, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'student_profiles'

    def __str__(self):
        return f"{self.user.full_name} — {self.cefr_level}"