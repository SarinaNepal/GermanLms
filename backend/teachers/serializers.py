from rest_framework import serializers
from .models import TeacherProfile


class TeacherProfileSerializer(serializers.ModelSerializer):

    # Read-only user info from related User model
    email = serializers.EmailField(source='user.email', read_only=True)
    full_name = serializers.CharField(source='user.full_name', read_only=True)

    class Meta:
        model = TeacherProfile
        fields = [
            'id', 'email', 'full_name',
            'bio', 'experience_years', 'certifications',
            'intro_video_url', 'profile_picture', 'hourly_rate',
            'phone', 'is_verified',
            'created_at', 'updated_at',
        ]
        # is_verified can only be set by admin — not by teacher
        read_only_fields = ['id', 'email', 'full_name', 'is_verified', 'created_at', 'updated_at']


class PublicTeacherSerializer(serializers.ModelSerializer):
    """Stripped down serializer for public listing — no sensitive info"""

    full_name = serializers.CharField(source='user.full_name', read_only=True)

    class Meta:
        model = TeacherProfile
        fields = [
            'id', 'full_name', 'bio',
            'experience_years', 'certifications',
            'intro_video_url', 'profile_picture',
            'hourly_rate', 'is_verified',
        ]