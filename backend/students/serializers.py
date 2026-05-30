from rest_framework import serializers
from .models import StudentProfile


class StudentProfileSerializer(serializers.ModelSerializer):

    # Show user info as read-only — can't change email/role from here
    email = serializers.EmailField(source='user.email', read_only=True)
    full_name = serializers.CharField(source='user.full_name', read_only=True)

    class Meta:
        model = StudentProfile
        fields = [
            'id', 'email', 'full_name',
            'bio', 'cefr_level', 'profile_picture',
            'date_of_birth', 'phone',
            'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'email', 'full_name', 'created_at', 'updated_at']