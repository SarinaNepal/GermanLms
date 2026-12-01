from django.urls import path
from . import views

urlpatterns = [
    # Private — teacher manages own profile
    path('profile/', views.profile, name='teacher-profile'),

    # Public — anyone can browse teachers
    path('', views.teacher_list, name='teacher-list'),
    path('<uuid:pk>/', views.teacher_detail, name='teacher-detail'),
]