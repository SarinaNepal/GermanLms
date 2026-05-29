from django.core.mail import send_mail
from django.conf import settings
from django.utils import timezone
from datetime import timedelta
from .models import EmailVerificationToken


def create_verification_token(user):
    """Create or replace a verification token for the user."""
    EmailVerificationToken.objects.filter(user=user).delete()
    token = EmailVerificationToken.objects.create(
        user=user,
        expires_at=timezone.now() + timedelta(hours=24),
    )
    return token


def send_verification_email(user, token):
    verify_url = f"{settings.FRONTEND_URL}/verify-email?token={token.token}"
    send_mail(
        subject="Verify your email – German Learning Platform",
        message=(
            f"Hi {user.full_name},\n\n"
            f"Please verify your email by clicking the link below:\n{verify_url}\n\n"
            f"This link expires in 24 hours.\n\n"
            f"If you didn't register, ignore this email."
        ),
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[user.email],
        fail_silently=False,
    )