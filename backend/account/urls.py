from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from . import views

urlpatterns = [
    path("register/", views.register, name="auth-register"),
    path("verify-email/", views.verify_email, name="auth-verify-email"),
    path("login/", views.login, name="auth-login"),
    path("token/refresh/", TokenRefreshView.as_view(), name="auth-token-refresh"),
    path("me/", views.me, name="auth-me"),
    path('forgot-password/', views.forgot_password, name='auth-forgot-password'),
    path('reset-password/', views.reset_password, name='auth-reset-password'),
]