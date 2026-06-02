from rest_framework import serializers
from .models import Availability, Booking


class AvailabilitySerializer(serializers.ModelSerializer):
    day_name = serializers.CharField(source='get_day_of_week_display', read_only=True)

    class Meta:
        model = Availability
        fields = [
            'id', 'day_of_week', 'day_name',
            'start_time', 'end_time', 'is_active',
            'created_at',
        ]
        read_only_fields = ['id', 'day_name', 'created_at']


class BookingSerializer(serializers.ModelSerializer):
    student_name = serializers.CharField(source='student.full_name', read_only=True)
    teacher_name = serializers.CharField(source='teacher.full_name', read_only=True)
    day_name = serializers.CharField(source='availability.get_day_of_week_display', read_only=True)
    start_time = serializers.TimeField(source='availability.start_time', read_only=True)
    end_time = serializers.TimeField(source='availability.end_time', read_only=True)

    class Meta:
        model = Booking
        fields = [
            'id', 'student_name', 'teacher_name',
            'day_name', 'start_time', 'end_time',
            'date', 'status', 'meeting_link', 'note',
            'created_at', 'updated_at',
        ]
        read_only_fields = [
            'id', 'student_name', 'teacher_name',
            'day_name', 'start_time', 'end_time',
            'created_at', 'updated_at',
        ]


class CreateBookingSerializer(serializers.Serializer):
    availability_id = serializers.UUIDField()
    date = serializers.DateField()
    note = serializers.CharField(required=False, allow_blank=True)


class ConfirmBookingSerializer(serializers.Serializer):
    meeting_link = serializers.URLField()