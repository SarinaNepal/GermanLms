from django.urls import path
from . import views

urlpatterns = [
    # Public
    path('', views.exam_list, name='exam-list'),
    path('<uuid:pk>/', views.exam_detail, name='exam-detail'),

    # Student — take exam
    path('<uuid:pk>/start/', views.start_exam, name='start-exam'),
    path('attempts/<uuid:attempt_id>/submit/', views.submit_exam, name='submit-exam'),
    path('attempts/<uuid:attempt_id>/result/', views.attempt_result, name='attempt-result'),
    path('attempts/my/', views.my_attempts, name='my-attempts'),

    # Admin/Teacher — manage exams
    path('manage/', views.manage_exams, name='manage-exams'),
    path('manage/<uuid:pk>/', views.manage_exam_detail, name='manage-exam-detail'),
    path('manage/<uuid:exam_pk>/sections/', views.add_section, name='add-section'),
    path('manage/sections/<uuid:section_pk>/questions/', views.add_question, name='add-question'),

    # Grading
    path('attempts/<uuid:attempt_id>/grade/<uuid:question_id>/', views.grade_essay, name='grade-essay'),
]