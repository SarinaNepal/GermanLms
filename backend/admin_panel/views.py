from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework import status

from core.permission import IsAdmin
from account.models import User
from teachers.models import TeacherProfile
from courses.models import Course, Enrollment
from scheduling.models import Booking
from resources.models import Resource


# ── Stats ─────────────────────────────────────────────────────────────────────

@api_view(['GET'])
@permission_classes([IsAdmin])
def stats(request):
    return Response({
        'total_users': User.objects.count(),
        'total_students': User.objects.filter(role='student').count(),
        'total_teachers': User.objects.filter(role='teacher').count(),
        'verified_teachers': TeacherProfile.objects.filter(is_verified=True).count(),
        'total_courses': Course.objects.count(),
        'published_courses': Course.objects.filter(status='published').count(),
        'total_enrollments': Enrollment.objects.count(),
        'total_bookings': Booking.objects.count(),
        'pending_bookings': Booking.objects.filter(status='pending').count(),
        'total_resources': Resource.objects.count(),
        'premium_resources': Resource.objects.filter(is_premium=True).count(),
    })


# ── Users ─────────────────────────────────────────────────────────────────────

@api_view(['GET'])
@permission_classes([IsAdmin])
def users_list(request):
    role = request.query_params.get('role')
    search = request.query_params.get('search')

    users = User.objects.all().order_by('-date_joined')
    if role:
        users = users.filter(role=role)
    if search:
        users = users.filter(email__icontains=search) | users.filter(full_name__icontains=search)

    data = [{
        'id': str(u.id),
        'email': u.email,
        'full_name': u.full_name,
        'role': u.role,
        'is_active': u.is_active,
        'is_email_verified': u.is_email_verified,
        'date_joined': u.date_joined,
    } for u in users]

    return Response(data)


@api_view(['PATCH'])
@permission_classes([IsAdmin])
def toggle_user_active(request, pk):
    try:
        user = User.objects.get(pk=pk)
    except User.DoesNotExist:
        return Response({'error': 'User not found.'}, status=status.HTTP_404_NOT_FOUND)

    if user.role == 'admin':
        return Response({'error': 'Cannot deactivate admin.'}, status=status.HTTP_400_BAD_REQUEST)

    user.is_active = not user.is_active
    user.save(update_fields=['is_active'])
    return Response({'is_active': user.is_active})


# ── Teachers ──────────────────────────────────────────────────────────────────

@api_view(['GET'])
@permission_classes([IsAdmin])
def teachers_list(request):
    profiles = TeacherProfile.objects.select_related('user').all()

    data = [{
        'id': str(p.id),
        'user_id': str(p.user.id),
        'full_name': p.user.full_name,
        'email': p.user.email,
        'bio': p.bio,
        'experience_years': p.experience_years,
        'certifications': p.certifications,
        'hourly_rate': str(p.hourly_rate) if p.hourly_rate else None,
        'is_verified': p.is_verified,
        'is_active': p.user.is_active,
    } for p in profiles]

    return Response(data)


@api_view(['PATCH'])
@permission_classes([IsAdmin])
def toggle_teacher_verified(request, pk):
    try:
        profile = TeacherProfile.objects.get(pk=pk)
    except TeacherProfile.DoesNotExist:
        return Response({'error': 'Teacher not found.'}, status=status.HTTP_404_NOT_FOUND)

    profile.is_verified = not profile.is_verified
    profile.save(update_fields=['is_verified'])
    return Response({'is_verified': profile.is_verified})


# ── Courses ───────────────────────────────────────────────────────────────────

@api_view(['GET'])
@permission_classes([IsAdmin])
def courses_list(request):
    courses = Course.objects.select_related('teacher').all()

    data = [{
        'id': str(c.id),
        'title': c.title,
        'teacher_name': c.teacher.full_name,
        'cefr_level': c.cefr_level,
        'status': c.status,
        'price': str(c.price),
        'lesson_count': c.lessons.count(),
        'enrollment_count': c.enrollments.count(),
        'created_at': c.created_at,
    } for c in courses]

    return Response(data)


@api_view(['PATCH'])
@permission_classes([IsAdmin])
def toggle_course_status(request, pk):
    try:
        course = Course.objects.get(pk=pk)
    except Course.DoesNotExist:
        return Response({'error': 'Course not found.'}, status=status.HTTP_404_NOT_FOUND)

    course.status = 'published' if course.status == 'draft' else 'draft'
    course.save(update_fields=['status'])
    return Response({'status': course.status})


# ── Resources ─────────────────────────────────────────────────────────────────

@api_view(['GET'])
@permission_classes([IsAdmin])
def resources_list(request):
    resources = Resource.objects.select_related('uploaded_by').all()

    data = [{
        'id': str(r.id),
        'title': r.title,
        'resource_type': r.resource_type,
        'cefr_level': r.cefr_level,
        'is_premium': r.is_premium,
        'uploaded_by_name': r.uploaded_by.full_name,
        'created_at': r.created_at,
    } for r in resources]

    return Response(data)


@api_view(['PATCH'])
@permission_classes([IsAdmin])
def toggle_resource_premium(request, pk):
    try:
        resource = Resource.objects.get(pk=pk)
    except Resource.DoesNotExist:
        return Response({'error': 'Resource not found.'}, status=status.HTTP_404_NOT_FOUND)

    resource.is_premium = not resource.is_premium
    resource.save(update_fields=['is_premium'])
    return Response({'is_premium': resource.is_premium})


# ── Bookings ──────────────────────────────────────────────────────────────────

@api_view(['GET'])
@permission_classes([IsAdmin])
def bookings_list(request):
    bookings = Booking.objects.select_related(
        'student', 'teacher', 'availability'
    ).all().order_by('-created_at')

    data = [{
        'id': str(b.id),
        'student_name': b.student.full_name,
        'teacher_name': b.teacher.full_name,
        'date': b.date,
        'status': b.status,
        'day_name': b.availability.get_day_of_week_display(),
        'start_time': str(b.availability.start_time),
        'created_at': b.created_at,
    } for b in bookings]

    return Response(data)