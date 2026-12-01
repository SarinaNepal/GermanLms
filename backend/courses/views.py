from django.shortcuts import render

# Create your views here.
from django.utils import timezone
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response

from account.models import User
from .models import Course, Lesson, Enrollment, Certificate
from .serializers import (
    CourseSerializer, CourseDetailSerializer,
    LessonSerializer, EnrollmentSerializer, CertificateSerializer
)


def is_teacher(user):
    return user.role == User.Role.TEACHER

def is_student(user):
    return user.role == User.Role.STUDENT


# ── Courses ───────────────────────────────────────────────────────────────────

@api_view(['GET', 'POST'])
@permission_classes([AllowAny])
def courses(request):

    # ── GET — public course listing ───────────────────────────────────────────
    if request.method == 'GET':
        queryset = Course.objects.filter(
            status='published'
        ).select_related('teacher')

        # Filter by CEFR level
        cefr = request.query_params.get('cefr_level')
        if cefr:
            queryset = queryset.filter(cefr_level=cefr)

        return Response(CourseSerializer(queryset, many=True).data)

    # ── POST — teacher creates course ─────────────────────────────────────────
    if not request.user.is_authenticated:
        return Response({'error': 'Authentication required.'}, status=status.HTTP_401_UNAUTHORIZED)

    if not is_teacher(request.user):
        return Response({'error': 'Only teachers can create courses.'}, status=status.HTTP_403_FORBIDDEN)

    serializer = CourseSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    serializer.save(teacher=request.user)
    return Response(serializer.data, status=status.HTTP_201_CREATED)


@api_view(['GET', 'PATCH', 'DELETE'])
@permission_classes([AllowAny])
def course_detail(request, pk):
    try:
        course = Course.objects.select_related('teacher').prefetch_related(
            'lessons__resources'
        ).get(pk=pk)
    except Course.DoesNotExist:
        return Response({'error': 'Course not found.'}, status=status.HTTP_404_NOT_FOUND)

    # ── GET — anyone can view published course ────────────────────────────────
    if request.method == 'GET':
        return Response(CourseDetailSerializer(course).data)

    # ── PATCH / DELETE — only course teacher ─────────────────────────────────
    if not request.user.is_authenticated:
        return Response({'error': 'Authentication required.'}, status=status.HTTP_401_UNAUTHORIZED)

    if course.teacher != request.user:
        return Response({'error': 'Permission denied.'}, status=status.HTTP_403_FORBIDDEN)

    if request.method == 'PATCH':
        serializer = CourseSerializer(course, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    if request.method == 'DELETE':
        course.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


# ── Lessons ───────────────────────────────────────────────────────────────────

@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def lessons(request, course_pk):
    try:
        course = Course.objects.get(pk=course_pk)
    except Course.DoesNotExist:
        return Response({'error': 'Course not found.'}, status=status.HTTP_404_NOT_FOUND)

    # ── GET — enrolled students and teacher can view lessons ──────────────────
    if request.method == 'GET':
        is_enrolled = Enrollment.objects.filter(
            student=request.user, course=course, status='active'
        ).exists()
        is_owner = course.teacher == request.user

        if not is_enrolled and not is_owner:
            return Response(
                {'error': 'Enroll in this course to access lessons.'},
                status=status.HTTP_403_FORBIDDEN
            )

        return Response(LessonSerializer(
            course.lessons.prefetch_related('resources'), many=True
        ).data)

    # ── POST — only course teacher can add lessons ────────────────────────────
    if not is_teacher(request.user) or course.teacher != request.user:
        return Response({'error': 'Only the course teacher can add lessons.'}, status=status.HTTP_403_FORBIDDEN)

    serializer = LessonSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    serializer.save(course=course)
    return Response(serializer.data, status=status.HTTP_201_CREATED)


# ── Enrollment ────────────────────────────────────────────────────────────────

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def enroll(request, course_pk):
    if not is_student(request.user):
        return Response({'error': 'Only students can enroll.'}, status=status.HTTP_403_FORBIDDEN)

    try:
        course = Course.objects.get(pk=course_pk, status='published')
    except Course.DoesNotExist:
        return Response({'error': 'Course not found.'}, status=status.HTTP_404_NOT_FOUND)

    if Enrollment.objects.filter(student=request.user, course=course).exists():
        return Response({'error': 'Already enrolled.'}, status=status.HTTP_400_BAD_REQUEST)

    enrollment = Enrollment.objects.create(student=request.user, course=course)
    return Response(EnrollmentSerializer(enrollment).data, status=status.HTTP_201_CREATED)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def my_enrollments(request):
    """Student's enrolled courses"""
    if not is_student(request.user):
        return Response({'error': 'Only students can view enrollments.'}, status=status.HTTP_403_FORBIDDEN)

    enrollments = Enrollment.objects.filter(
        student=request.user
    ).select_related('course__teacher')

    return Response(EnrollmentSerializer(enrollments, many=True).data)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def complete_course(request, course_pk):
    """Mark course as complete and auto-generate certificate"""
    if not is_student(request.user):
        return Response({'error': 'Only students can complete courses.'}, status=status.HTTP_403_FORBIDDEN)

    try:
        enrollment = Enrollment.objects.get(
            student=request.user, course_id=course_pk, status='active'
        )
    except Enrollment.DoesNotExist:
        return Response({'error': 'Enrollment not found.'}, status=status.HTTP_404_NOT_FOUND)

    # Mark as completed
    enrollment.status = 'completed'
    enrollment.completed_at = timezone.now()
    enrollment.save()

    # Auto-generate certificate
    certificate = Certificate.objects.create(
        student=request.user,
        course=enrollment.course,
        enrollment=enrollment,
    )

    return Response({
        'message': 'Course completed!',
        'certificate': CertificateSerializer(certificate).data
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def my_certificates(request):
    """Student's certificates"""
    if not is_student(request.user):
        return Response({'error': 'Only students can view certificates.'}, status=status.HTTP_403_FORBIDDEN)

    certificates = Certificate.objects.filter(
        student=request.user
    ).select_related('course', 'student')

    return Response(CertificateSerializer(certificates, many=True).data)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def teacher_courses(request):
    """Teacher's own courses including drafts"""
    if not is_teacher(request.user):
        return Response({'error': 'Only teachers can view this.'}, status=status.HTTP_403_FORBIDDEN)

    courses = Course.objects.filter(teacher=request.user).prefetch_related('lessons')
    return Response(CourseSerializer(courses, many=True).data)