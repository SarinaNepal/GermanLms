from rest_framework import serializers
from .models import User
from django.contrib.auth.password_validation import validate_password
import bcrypt


class RegisterSerializer(serializers.ModelSerializer):
    password1 = serializers.CharField(write_only=True, validators=[validate_password])
    password2 = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ['email', 'full_name', 'phone_num', 'password1', 'password2']

    def validate(self, attrs):
        if attrs['password1'] != attrs['password2']:
            raise serializers.ValidationError({'password': 'Passwords do not match'})
        return attrs

    def create(self, validated_data):
        validated_data.pop('password2')
        password = validated_data.pop('password1')

        # 🔐 bcrypt hashing
        hashed_password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
        validated_data['password'] = hashed_password.decode('utf-8')

        user = User.objects.create(**validated_data)
        return user


class UserProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = [
            'email',
            'full_name',
            'phone_num',
            'role',
            'bio',
            'profile_picture',
            'is_active',
            'is_staff',
            'created_at',
            'updated_at'
        ]
        read_only_fields = ['is_active', 'is_staff', 'created_at', 'updated_at']