from django.shortcuts import render
from django.db import transaction

# Create your views here.
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken



from django.utils import timezone
from datetime import timedelta
import resend
from django.conf import settings


from .models import EmailVerificationToken
from .serializers import (
    RegisterSerializer,
    LoginSerializer,
    EmailVerifySerializer,
    UserSerializer,
)
from .emails import create_verification_token, send_verification_email


def get_tokens_for_user(user):
    refresh = RefreshToken.for_user(user)
    refresh["role"] = user.role  # embed role in JWT payload
    return {
        "refresh": str(refresh),
        "access": str(refresh.access_token),
    }


@api_view(["POST"])
@permission_classes([AllowAny])
def register(request):
    serializer = RegisterSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    with transaction.atomic():
        user = serializer.save()
        token = create_verification_token(user)

    try:
        send_verification_email(user, token)
    except Exception as e:
        print(f"Email sending failed: {e}")

    return Response(
        {"message": "Registration successful. Check your email."},
        status=status.HTTP_201_CREATED,
    )

@api_view(["POST"])
@permission_classes([AllowAny])
def verify_email(request):
    serializer = EmailVerifySerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    try:
        token_obj = EmailVerificationToken.objects.select_related("user").get(
            token=serializer.validated_data["token"]
        )
    except EmailVerificationToken.DoesNotExist:
        return Response({"error": "Invalid token."}, status=status.HTTP_400_BAD_REQUEST)

    if not token_obj.is_valid():
        token_obj.delete()
        return Response({"error": "Token has expired. Please register again."}, status=status.HTTP_400_BAD_REQUEST)

    user = token_obj.user
    user.is_email_verified = True
    user.save(update_fields=["is_email_verified"])
    token_obj.delete()

    return Response({"message": "Email verified successfully. You can now log in."})


@api_view(["POST"])
@permission_classes([AllowAny])
def login(request):
    serializer = LoginSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    user = serializer.validated_data["user"]
    tokens = get_tokens_for_user(user)

    return Response(
        {
            "tokens": tokens,
            "user": UserSerializer(user).data,
        }
    )



@api_view(['POST'])
@permission_classes([AllowAny])
def forgot_password(request):
    email = request.data.get('email')
    if not email:
        return Response({'error': 'Email is required.'}, status=status.HTTP_400_BAD_REQUEST)

    try:
        from account.models import User
        user = User.objects.get(email=email)
    except:
        # Don't reveal if email exists or not
        return Response({'message': 'If this email exists, a reset link has been sent.'})

    # Reuse EmailVerificationToken for password reset
    EmailVerificationToken.objects.filter(user=user).delete()
    token = EmailVerificationToken.objects.create(
        user=user,
        expires_at=timezone.now() + timedelta(hours=1),
    )

    reset_url = f"{settings.FRONTEND_URL}/reset-password?token={token.token}"
    resend.api_key = settings.RESEND_API_KEY

    try:
        resend.Emails.send({
            "from": settings.DEFAULT_FROM_EMAIL,
            "to": user.email,
            "subject": "Reset your password — DeutschWeg",
            "html": f"""
                <h2>Hi {user.full_name},</h2>
                <p>Click below to reset your password. Link expires in 1 hour.</p>
                <a href="{reset_url}" style="padding:12px 24px;background:#1C1C1E;color:white;border-radius:8px;text-decoration:none;">
                    Reset Password
                </a>
                <p>If you didn't request this, ignore this email.</p>
            """,
        })
    except Exception as e:
        print(f"Reset email failed: {e}")

    return Response({'message': 'If this email exists, a reset link has been sent.'})


@api_view(['POST'])
@permission_classes([AllowAny])
def reset_password(request):
    token = request.data.get('token')
    password = request.data.get('password')

    if not token or not password:
        return Response({'error': 'Token and password are required.'}, status=status.HTTP_400_BAD_REQUEST)

    if len(password) < 8:
        return Response({'error': 'Password must be at least 8 characters.'}, status=status.HTTP_400_BAD_REQUEST)

    try:
        token_obj = EmailVerificationToken.objects.select_related('user').get(token=token)
    except EmailVerificationToken.DoesNotExist:
        return Response({'error': 'Invalid or expired token.'}, status=status.HTTP_400_BAD_REQUEST)

    if not token_obj.is_valid():
        token_obj.delete()
        return Response({'error': 'Token has expired. Request a new reset link.'}, status=status.HTTP_400_BAD_REQUEST)

    user = token_obj.user
    user.set_password(password)
    user.save()
    token_obj.delete()

    return Response({'message': 'Password reset successfully. You can now log in.'})


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def me(request):
    return Response(UserSerializer(request.user).data)




