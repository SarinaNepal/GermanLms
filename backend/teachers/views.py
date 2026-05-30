from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response

from account.models import User
from .models import TeacherProfile
from .serializers import TeacherProfileSerializer, PublicTeacherSerializer


def is_teacher(user):
    return user.role == User.Role.TEACHER


# ── Private endpoints (teacher only) ─────────────────────────────────────────

@api_view(['GET', 'POST', 'PATCH'])
@permission_classes([IsAuthenticated])
def profile(request):

    # Block non-teachers
    if not is_teacher(request.user):
        return Response(
            {'error': 'Only teachers can access this endpoint.'},
            status=status.HTTP_403_FORBIDDEN
        )

    # ── GET ───────────────────────────────────────────────────────────────────
    if request.method == 'GET':
        try:
            teacher_profile = TeacherProfile.objects.get(user=request.user)
            return Response(TeacherProfileSerializer(teacher_profile).data)
        except TeacherProfile.DoesNotExist:
            return Response(
                {'error': 'Profile not found. Please create one.'},
                status=status.HTTP_404_NOT_FOUND
            )

    # ── POST — create profile (only once) ────────────────────────────────────
    if request.method == 'POST':
        if TeacherProfile.objects.filter(user=request.user).exists():
            return Response(
                {'error': 'Profile already exists. Use PATCH to update.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        serializer = TeacherProfileSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(user=request.user)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    # ── PATCH — update existing profile ──────────────────────────────────────
    if request.method == 'PATCH':
        try:
            teacher_profile = TeacherProfile.objects.get(user=request.user)
        except TeacherProfile.DoesNotExist:
            return Response(
                {'error': 'Profile not found. Please create one first.'},
                status=status.HTTP_404_NOT_FOUND
            )
        serializer = TeacherProfileSerializer(
            teacher_profile, data=request.data, partial=True
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)


# ── Public endpoints (before login) ──────────────────────────────────────────

@api_view(['GET'])
@permission_classes([AllowAny])
def teacher_list(request):
    """Public list — only show verified teachers"""
    teachers = TeacherProfile.objects.filter(
        is_verified=True
    ).select_related('user')
    return Response(PublicTeacherSerializer(teachers, many=True).data)


@api_view(['GET'])
@permission_classes([AllowAny])
def teacher_detail(request, pk):
    """Public detail — single verified teacher"""
    try:
        teacher = TeacherProfile.objects.select_related('user').get(
            pk=pk, is_verified=True
        )
        return Response(PublicTeacherSerializer(teacher).data)
    except TeacherProfile.DoesNotExist:
        return Response(
            {'error': 'Teacher not found.'},
            status=status.HTTP_404_NOT_FOUND
        )