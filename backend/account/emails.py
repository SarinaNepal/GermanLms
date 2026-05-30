import resend
from django.conf import settings
from django.utils import timezone
from datetime import timedelta
from .models import EmailVerificationToken

resend.api_key = settings.RESEND_API_KEY


def create_verification_token(user):
    EmailVerificationToken.objects.filter(user=user).delete()
    return EmailVerificationToken.objects.create(
        user=user,
        expires_at=timezone.now() + timedelta(hours=24),
    )


def send_verification_email(user, token):
    verify_url = f"{settings.FRONTEND_URL}/verify-email?token={token.token}"
    resend.Emails.send({
        "from": settings.DEFAULT_FROM_EMAIL,
        "to": user.email,
        "subject": "Verify your email – German Learning Platform",
        "html": f"""
            <h2>Hi {user.full_name},</h2>
            <p>Click below to verify your email. Link expires in 24 hours.</p>
            <a href="{verify_url}" style="padding:12px 24px;background:#4F46E5;color:white;border-radius:6px;text-decoration:none;">
                Verify Email
            </a>
            <p>Or copy this link: {verify_url}</p>
        """,
    })