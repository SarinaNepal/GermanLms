from django.shortcuts import render

# Create your views here.
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from account.models import User
from .models import StudentProfile
from .serializers import StudentProfileSerializer


def is_student(user):
    return user.role == User.Role.STUDENT


@api_view(['GET', 'POST', 'PATCH'])
@permission_classes([IsAuthenticated])
def profile(request):

    # Block non-students from accessing this endpoint
    if not is_student(request.user):
        return Response(
            {'error': 'Only students can access this endpoint.'},
            status=status.HTTP_403_FORBIDDEN
        )

    # ── GET — return profile if exists ───────────────────────────────────────
    if request.method == 'GET':
        try:
            student_profile = StudentProfile.objects.get(user=request.user)
            return Response(StudentProfileSerializer(student_profile).data)
        except StudentProfile.DoesNotExist:
            return Response(
                {'error': 'Profile not found. Please create one.'},
                status=status.HTTP_404_NOT_FOUND
            )

    # ── POST — create profile (only once) ────────────────────────────────────
    if request.method == 'POST':
        if StudentProfile.objects.filter(user=request.user).exists():
            return Response(
                {'error': 'Profile already exists. Use PATCH to update.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        serializer = StudentProfileSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(user=request.user)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    # ── PATCH — update existing profile ──────────────────────────────────────
    if request.method == 'PATCH':
        try:
            student_profile = StudentProfile.objects.get(user=request.user)
        except StudentProfile.DoesNotExist:
            return Response(
                {'error': 'Profile not found. Please create one first.'},
                status=status.HTTP_404_NOT_FOUND
            )
        serializer = StudentProfileSerializer(
            student_profile, data=request.data, partial=True
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)