from django.urls import path
from . import views

urlpatterns = [
    # Public + teacher
    path('', views.courses, name='course-list'),
    path('my/', views.teacher_courses, name='teacher-courses'),
    path('<uuid:pk>/', views.course_detail, name='course-detail'),

    # Lessons
    path('<uuid:course_pk>/lessons/', views.lessons, name='course-lessons'),

    # Enrollment
    path('<uuid:course_pk>/enroll/', views.enroll, name='course-enroll'),
    path('<uuid:course_pk>/complete/', views.complete_course, name='course-complete'),

    # Student
    path('enrollments/my/', views.my_enrollments, name='my-enrollments'),
    path('certificates/my/', views.my_certificates, name='my-certificates'),
]