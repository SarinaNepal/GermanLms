from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from account.models import User
from .models import Availability, Booking
from .serializers import (
    AvailabilitySerializer,
    BookingSerializer,
    CreateBookingSerializer,
    ConfirmBookingSerializer,
)


def is_teacher(user):
    return user.role == User.Role.TEACHER

def is_student(user):
    return user.role == User.Role.STUDENT


# ── Availability ──────────────────────────────────────────────────────────────

@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def availability(request):

    # ── GET — teacher sees own slots ──────────────────────────────────────────
    if request.method == 'GET':
        if not is_teacher(request.user):
            return Response(
                {'error': 'Only teachers can view their availability.'},
                status=status.HTTP_403_FORBIDDEN
            )
        slots = Availability.objects.filter(teacher=request.user)
        return Response(AvailabilitySerializer(slots, many=True).data)

    # ── POST — teacher creates a slot ─────────────────────────────────────────
    if not is_teacher(request.user):
        return Response(
            {'error': 'Only teachers can set availability.'},
            status=status.HTTP_403_FORBIDDEN
        )
    serializer = AvailabilitySerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    serializer.save(teacher=request.user)
    return Response(serializer.data, status=status.HTTP_201_CREATED)


@api_view(['DELETE', 'PATCH'])
@permission_classes([IsAuthenticated])
def availability_detail(request, pk):
    try:
        slot = Availability.objects.get(pk=pk, teacher=request.user)
    except Availability.DoesNotExist:
        return Response({'error': 'Slot not found.'}, status=status.HTTP_404_NOT_FOUND)

    # ── PATCH — toggle is_active ───────────────────────────────────────────────
    if request.method == 'PATCH':
        serializer = AvailabilitySerializer(slot, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    # ── DELETE — remove slot ──────────────────────────────────────────────────
    slot.delete()
    return Response(status=status.HTTP_204_NO_CONTENT)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def teacher_availability(request, teacher_id):
    """Student views a specific teacher's active availability by profile id"""
    from teachers.models import TeacherProfile
    try:
        profile = TeacherProfile.objects.get(pk=teacher_id)
        teacher_user = profile.user
    except TeacherProfile.DoesNotExist:
        return Response({'error': 'Teacher not found.'}, status=status.HTTP_404_NOT_FOUND)

    slots = Availability.objects.filter(
        teacher=teacher_user,
        is_active=True
    )
    return Response(AvailabilitySerializer(slots, many=True).data)
# ── Bookings ──────────────────────────────────────────────────────────────────

@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def bookings(request):

    # ── GET — student sees own bookings, teacher sees received bookings ────────
    if request.method == 'GET':
        if is_student(request.user):
            qs = Booking.objects.filter(
                student=request.user
            ).select_related('teacher', 'availability')
        elif is_teacher(request.user):
            qs = Booking.objects.filter(
                teacher=request.user
            ).select_related('student', 'availability')
        else:
            return Response({'error': 'Permission denied.'}, status=status.HTTP_403_FORBIDDEN)

        return Response(BookingSerializer(qs, many=True).data)

    # ── POST — student creates a booking ──────────────────────────────────────
    if not is_student(request.user):
        return Response(
            {'error': 'Only students can book classes.'},
            status=status.HTTP_403_FORBIDDEN
        )

    serializer = CreateBookingSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    data = serializer.validated_data

    # Get the availability slot
    try:
        slot = Availability.objects.select_related('teacher').get(
            pk=data['availability_id'],
            is_active=True
        )
    except Availability.DoesNotExist:
        return Response({'error': 'Slot not found or unavailable.'}, status=status.HTTP_404_NOT_FOUND)

    # Check for duplicate booking
    if Booking.objects.filter(
        student=request.user,
        teacher=slot.teacher,
        availability=slot,
        date=data['date']
    ).exists():
        return Response({'error': 'You already have a booking for this slot.'}, status=status.HTTP_400_BAD_REQUEST)

    booking = Booking.objects.create(
        student=request.user,
        teacher=slot.teacher,
        availability=slot,
        date=data['date'],
        note=data.get('note', ''),
    )

    return Response(BookingSerializer(booking).data, status=status.HTTP_201_CREATED)


@api_view(['PATCH'])
@permission_classes([IsAuthenticated])
def confirm_booking(request, pk):
    """Teacher confirms booking and adds meeting link"""
    try:
        booking = Booking.objects.get(pk=pk, teacher=request.user)
    except Booking.DoesNotExist:
        return Response({'error': 'Booking not found.'}, status=status.HTTP_404_NOT_FOUND)

    if not is_teacher(request.user):
        return Response({'error': 'Only teachers can confirm bookings.'}, status=status.HTTP_403_FORBIDDEN)

    serializer = ConfirmBookingSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    booking.status = Booking.Status.CONFIRMED
    booking.meeting_link = serializer.validated_data['meeting_link']
    booking.save(update_fields=['status', 'meeting_link'])

    return Response(BookingSerializer(booking).data)


@api_view(['PATCH'])
@permission_classes([IsAuthenticated])
def update_meeting_link(request, pk):
    """Teacher updates meeting link anytime"""
    try:
        booking = Booking.objects.get(pk=pk, teacher=request.user)
    except Booking.DoesNotExist:
        return Response({'error': 'Booking not found.'}, status=status.HTTP_404_NOT_FOUND)

    meeting_link = request.data.get('meeting_link', '')
    if not meeting_link:
        return Response({'error': 'Meeting link is required.'}, status=status.HTTP_400_BAD_REQUEST)

    booking.meeting_link = meeting_link
    booking.save(update_fields=['meeting_link'])

    return Response(BookingSerializer(booking).data)


@api_view(['PATCH'])
@permission_classes([IsAuthenticated])
def cancel_booking(request, pk):
    """Student or teacher can cancel a booking"""
    try:
        # Student cancels own booking, teacher cancels received booking
        if is_student(request.user):
            booking = Booking.objects.get(pk=pk, student=request.user)
        else:
            booking = Booking.objects.get(pk=pk, teacher=request.user)
    except Booking.DoesNotExist:
        return Response({'error': 'Booking not found.'}, status=status.HTTP_404_NOT_FOUND)

    if booking.status == Booking.Status.COMPLETED:
        return Response({'error': 'Cannot cancel a completed booking.'}, status=status.HTTP_400_BAD_REQUEST)

    booking.status = Booking.Status.CANCELLED
    booking.save(update_fields=['status'])

    return Response(BookingSerializer(booking).data)