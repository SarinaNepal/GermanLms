from django.shortcuts import render
from django.db import transaction

# Create your views here.
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken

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


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def me(request):
    return Response(UserSerializer(request.user).data)