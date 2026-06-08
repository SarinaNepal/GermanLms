from django.urls import path
from . import views

urlpatterns = [
    path('', views.list_resources, name='resource-list'),
    path('upload/', views.upload_resource, name='resource-upload'),
    path('<uuid:pk>/', views.resource_detail, name='resource-detail'),
    path('<uuid:pk>/delete/', views.delete_resource, name='resource-delete'),
    path('<uuid:pk>/grant-access/', views.grant_access, name='resource-grant-access'),
    path('<uuid:pk>/revoke-access/', views.revoke_access, name='resource-revoke-access'),
    path('<uuid:pk>/accesses/', views.resource_accesses, name='resource-accesses'),
]