from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from .serializers import RegisterSerializer, UserProfileSerializer
from .models import User
import bcrypt


# -----------------------
# Register View
# -----------------------
class RegisterView(APIView):

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response({
            "message": "User registered successfully",
            "user": UserProfileSerializer(user).data
        }, status=status.HTTP_201_CREATED)


# -----------------------
# Login View (FIXED)
# -----------------------
class LoginView(APIView):

    def post(self, request):
        email = request.data.get("email")
        password = request.data.get("password")

        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            return Response({"error": "Invalid credentials"}, status=status.HTTP_401_UNAUTHORIZED)

        # 🔐 bcrypt password check
        if bcrypt.checkpw(password.encode('utf-8'), user.password.encode('utf-8')):
            return Response({
                "message": "Login successful",
                "user": UserProfileSerializer(user).data
            }, status=status.HTTP_200_OK)

        return Response({"error": "Invalid credentials"}, status=status.HTTP_401_UNAUTHORIZED)


# -----------------------
# Profile View
# -----------------------
class ProfileView(APIView):

    def get(self, request):
        user = request.user
        serializer = UserProfileSerializer(user)
        return Response(serializer.data, status=status.HTTP_200_OK)