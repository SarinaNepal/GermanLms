from django.urls import path
from . import views

urlpatterns = [
    path('stats/', views.stats, name='admin-stats'),

    # Users
    path('users/', views.users_list, name='admin-users'),
    path('users/<uuid:pk>/toggle-active/', views.toggle_user_active, name='admin-toggle-user'),

    # Teachers
    path('teachers/', views.teachers_list, name='admin-teachers'),
    path('teachers/<uuid:pk>/toggle-verified/', views.toggle_teacher_verified, name='admin-toggle-teacher'),

    # Courses
    path('courses/', views.courses_list, name='admin-courses'),
    path('courses/<uuid:pk>/toggle-status/', views.toggle_course_status, name='admin-toggle-course'),

    # Resources
    path('resources/', views.resources_list, name='admin-resources'),
    path('resources/<uuid:pk>/toggle-premium/', views.toggle_resource_premium, name='admin-toggle-resource'),

    # Bookings
    path('bookings/', views.bookings_list, name='admin-bookings'),
]