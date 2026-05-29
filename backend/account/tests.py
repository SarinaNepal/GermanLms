from django.test import TestCase

# Create your tests here.
from django.test import TestCase
from django.utils import timezone
from datetime import timedelta
from rest_framework.test import APIClient
from rest_framework import status
from .models import User, EmailVerificationToken


class AuthTests(TestCase):

    def setUp(self):
        self.client = APIClient()

    # ── Register ──────────────────────────────────────────────────────────────

    def test_register_student(self):
        res = self.client.post("/api/auth/register/", {
            "email": "student@test.com",
            "full_name": "Test Student",
            "password": "strongpass123",
            "role": "student",
        })
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        self.assertTrue(User.objects.filter(email="student@test.com").exists())

    def test_register_teacher(self):
        res = self.client.post("/api/auth/register/", {
            "email": "teacher@test.com",
            "full_name": "Test Teacher",
            "password": "strongpass123",
            "role": "teacher",
        })
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)

    def test_cannot_register_as_admin(self):
        res = self.client.post("/api/auth/register/", {
            "email": "hacker@test.com",
            "full_name": "Evil Admin",
            "password": "strongpass123",
            "role": "admin",
        })
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)

    def test_duplicate_email_fails(self):
        User.objects.create_user(email="dup@test.com", password="pass", full_name="Dup")
        res = self.client.post("/api/auth/register/", {
            "email": "dup@test.com",
            "full_name": "Another",
            "password": "strongpass123",
            "role": "student",
        })
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)

    # ── Email Verification ────────────────────────────────────────────────────

    def _make_verified_user(self, email="v@test.com"):
        user = User.objects.create_user(
            email=email, password="pass123", full_name="Verified", role="student"
        )
        user.is_email_verified = True
        user.save()
        return user

    def test_verify_email_valid_token(self):
        user = User.objects.create_user(
            email="unverified@test.com", password="pass", full_name="U"
        )
        token = EmailVerificationToken.objects.create(
            user=user, expires_at=timezone.now() + timedelta(hours=1)
        )
        res = self.client.post("/api/auth/verify-email/", {"token": str(token.token)})
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        user.refresh_from_db()
        self.assertTrue(user.is_email_verified)

    def test_verify_email_expired_token(self):
        user = User.objects.create_user(
            email="exp@test.com", password="pass", full_name="E"
        )
        token = EmailVerificationToken.objects.create(
            user=user, expires_at=timezone.now() - timedelta(hours=1)  # already expired
        )
        res = self.client.post("/api/auth/verify-email/", {"token": str(token.token)})
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)

    def test_verify_email_invalid_token(self):
        res = self.client.post("/api/auth/verify-email/", {"token": "00000000-0000-0000-0000-000000000000"})
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)

    # ── Login ─────────────────────────────────────────────────────────────────

    def test_login_success(self):
        user = self._make_verified_user()
        res = self.client.post("/api/auth/login/", {"email": "v@test.com", "password": "pass123"})
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertIn("access", res.data["tokens"])
        self.assertIn("refresh", res.data["tokens"])
        self.assertEqual(res.data["user"]["role"], "student")

    def test_login_unverified_fails(self):
        User.objects.create_user(email="u@test.com", password="pass123", full_name="U")
        res = self.client.post("/api/auth/login/", {"email": "u@test.com", "password": "pass123"})
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)

    def test_login_wrong_password(self):
        self._make_verified_user("wp@test.com")
        res = self.client.post("/api/auth/login/", {"email": "wp@test.com", "password": "wrong"})
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)

    # ── /me ───────────────────────────────────────────────────────────────────

    def test_me_authenticated(self):
        user = self._make_verified_user("me@test.com")
        self.client.force_authenticate(user=user)
        res = self.client.get("/api/auth/me/")
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data["email"], "me@test.com")

    def test_me_unauthenticated(self):
        res = self.client.get("/api/auth/me/")
        self.assertEqual(res.status_code, status.HTTP_401_UNAUTHORIZED)