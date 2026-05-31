from django.urls import path
from . import views

urlpatterns = [
    path('', views.list_resources, name='resource-list'),
    path('upload/', views.upload_resource, name='resource-upload'),
    path('<uuid:pk>/', views.resource_detail, name='resource-detail'),
    path('<uuid:pk>/delete/', views.delete_resource, name='resource-delete'),
]