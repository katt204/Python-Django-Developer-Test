from django.test import TestCase
from rest_framework import status
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken

from user.models import User


class UserAuthTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.admin = User.objects.create_user(
            email="admin@test.com",
            password="adminpass123",
            role="admin",
            first_name="Ada",
            last_name="Admin",
            phone_number="111",
        )
        self.rider = User.objects.create_user(
            email="rider@test.com",
            password="riderpass123",
            role="rider",
            first_name="Riley",
            last_name="Rider",
            phone_number="222",
        )

    def test_admin_can_list_users(self):
        token = RefreshToken.for_user(self.admin).access_token
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
        response = self.client.get("/api/users/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(response.data["count"], 2)

    def test_rider_cannot_list_users(self):
        token = RefreshToken.for_user(self.rider).access_token
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
        response = self.client.get("/api/users/")
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
