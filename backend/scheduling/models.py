from django.db import models

# Create your models here.
import uuid
from django.db import models
from account.models import User


class Availability(models.Model):

    class DayOfWeek(models.IntegerChoices):
        MONDAY = 0, 'Monday'
        TUESDAY = 1, 'Tuesday'
        WEDNESDAY = 2, 'Wednesday'
        THURSDAY = 3, 'Thursday'
        FRIDAY = 4, 'Friday'
        SATURDAY = 5, 'Saturday'
        SUNDAY = 6, 'Sunday'

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    # Teacher who set this availability
    teacher = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='availability'
    )

    day_of_week = models.IntegerField(choices=DayOfWeek.choices)
    start_time = models.TimeField()
    end_time = models.TimeField()

    # If False — slot is hidden/unavailable temporarily
    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'availability'
        ordering = ['day_of_week', 'start_time']
        # No duplicate slots for same teacher
        unique_together = ['teacher', 'day_of_week', 'start_time']

    def __str__(self):
        return f"{self.teacher.full_name} — {self.get_day_of_week_display()} {self.start_time}"


class Booking(models.Model):

    class Status(models.TextChoices):
        PENDING = 'pending', 'Pending'
        CONFIRMED = 'confirmed', 'Confirmed'
        CANCELLED = 'cancelled', 'Cancelled'
        COMPLETED = 'completed', 'Completed'

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    student = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='bookings'
    )
    teacher = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='received_bookings'
    )
    availability = models.ForeignKey(
        Availability,
        on_delete=models.CASCADE,
        related_name='bookings'
    )

    # Specific date for this booking
    date = models.DateField()

    status = models.CharField(
        max_length=10,
        choices=Status.choices,
        default=Status.PENDING
    )

    # Teacher adds meeting link when confirming — can be updated anytime
    meeting_link = models.URLField(blank=True)

    # Student's note to teacher
    note = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'bookings'
        ordering = ['-date']
        # One booking per student per teacher per date per slot
        unique_together = ['student', 'teacher', 'availability', 'date']

    def __str__(self):
        return f"{self.student.full_name} → {self.teacher.full_name} on {self.date}"