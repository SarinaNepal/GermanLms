from django.urls import path
from . import views

urlpatterns = [
    # Teacher availability
    path('availability/', views.availability, name='availability'),
    path('availability/<uuid:pk>/', views.availability_detail, name='availability-detail'),
    path('availability/teacher/<uuid:teacher_id>/', views.teacher_availability, name='teacher-availability'),

    # Bookings
    path('bookings/', views.bookings, name='bookings'),
    path('bookings/<uuid:pk>/confirm/', views.confirm_booking, name='confirm-booking'),
    path('bookings/<uuid:pk>/cancel/', views.cancel_booking, name='cancel-booking'),
    path('bookings/<uuid:pk>/meeting-link/', views.update_meeting_link, name='update-meeting-link'),
]