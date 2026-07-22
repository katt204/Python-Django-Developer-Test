from datetime import timedelta

from django.test import TestCase
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken

from ride.models import Ride
from rideevent.models import RideEvent
from user.models import User


class RideAPITestCase(TestCase):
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
        self.driver = User.objects.create_user(
            email="driver@test.com",
            password="driverpass123",
            role="driver",
            first_name="Dana",
            last_name="Driver",
            phone_number="333",
        )
        self.other_rider = User.objects.create_user(
            email="other@test.com",
            password="otherpass123",
            role="rider",
            first_name="Omar",
            last_name="Other",
            phone_number="444",
        )

        now = timezone.now()
        self.ride_near = Ride.objects.create(
            status="pickup",
            id_rider=self.rider,
            id_driver=self.driver,
            pickup_latitude=14.5995,
            pickup_longitude=120.9842,
            dropoff_latitude=14.6760,
            dropoff_longitude=121.0437,
            pickup_time=now - timedelta(hours=1),
        )
        self.ride_far = Ride.objects.create(
            status="en-route",
            id_rider=self.other_rider,
            id_driver=self.driver,
            pickup_latitude=10.0,
            pickup_longitude=120.0,
            dropoff_latitude=10.1,
            dropoff_longitude=120.1,
            pickup_time=now - timedelta(hours=2),
        )
        self.ride_dropoff = Ride.objects.create(
            status="dropoff",
            id_rider=self.rider,
            id_driver=self.driver,
            pickup_latitude=14.6,
            pickup_longitude=121.0,
            dropoff_latitude=14.7,
            dropoff_longitude=121.1,
            pickup_time=now,
        )

        RideEvent.objects.create(
            id_ride=self.ride_near,
            description="Status changed to pickup",
        )
        RideEvent.objects.create(
            id_ride=self.ride_near,
            description="Old event",
            # created_at is auto_now_add; force old timestamp below
        )
        old_event = RideEvent.objects.filter(
            id_ride=self.ride_near, description="Old event"
        ).first()
        RideEvent.objects.filter(pk=old_event.pk).update(
            created_at=now - timedelta(hours=48)
        )

    def _auth(self, user):
        token = RefreshToken.for_user(user).access_token
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")

    def test_unauthenticated_rejected(self):
        response = self.client.get("/api/rides/")
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_non_admin_rejected(self):
        self._auth(self.rider)
        response = self.client.get("/api/rides/")
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertIn("Admin", response.data["detail"])

    def test_admin_can_list_rides(self):
        self._auth(self.admin)
        response = self.client.get("/api/rides/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("results", response.data)
        self.assertEqual(response.data["count"], 3)

    def test_ride_includes_rider_driver_and_todays_events(self):
        self._auth(self.admin)
        response = self.client.get("/api/rides/")
        rides = {item["id_ride"]: item for item in response.data["results"]}
        near = rides[self.ride_near.id_ride]

        self.assertEqual(near["rider"]["email"], "rider@test.com")
        self.assertEqual(near["driver"]["email"], "driver@test.com")
        descriptions = [e["description"] for e in near["todays_ride_events"]]
        self.assertIn("Status changed to pickup", descriptions)
        self.assertNotIn("Old event", descriptions)

    def test_filter_by_status(self):
        self._auth(self.admin)
        response = self.client.get("/api/rides/", {"status": "pickup"})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 1)
        self.assertEqual(
            response.data["results"][0]["id_ride"], self.ride_near.id_ride
        )

    def test_filter_by_rider_email(self):
        self._auth(self.admin)
        response = self.client.get(
            "/api/rides/", {"rider_email": "other@test.com"}
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 1)
        self.assertEqual(
            response.data["results"][0]["id_ride"], self.ride_far.id_ride
        )

    def test_sort_by_pickup_time_asc(self):
        self._auth(self.admin)
        response = self.client.get("/api/rides/", {"ordering": "pickup_time"})
        ids = [item["id_ride"] for item in response.data["results"]]
        self.assertEqual(
            ids,
            [
                self.ride_far.id_ride,
                self.ride_near.id_ride,
                self.ride_dropoff.id_ride,
            ],
        )

    def test_sort_by_distance(self):
        self._auth(self.admin)
        response = self.client.get(
            "/api/rides/",
            {
                "lat": "14.5995",
                "lng": "120.9842",
                "ordering": "distance",
            },
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        ids = [item["id_ride"] for item in response.data["results"]]
        self.assertEqual(ids[0], self.ride_near.id_ride)
        self.assertEqual(ids[-1], self.ride_far.id_ride)

    def test_distance_sort_requires_lat_lng(self):
        self._auth(self.admin)
        response = self.client.get("/api/rides/", {"ordering": "distance"})
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_pagination(self):
        self._auth(self.admin)
        response = self.client.get("/api/rides/", {"page_size": 2, "page": 1})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["results"]), 2)
        self.assertEqual(response.data["count"], 3)
        self.assertIsNotNone(response.data["next"])

    def test_list_query_count(self):
        """Ride list should use ~2–3 queries (rides+joins, events, optional COUNT)."""
        self.client.force_authenticate(user=self.admin)

        with self.assertNumQueries(3):
            response = self.client.get("/api/rides/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_login_returns_jwt(self):
        response = self.client.post(
            "/api/auth/login/",
            {"email": "admin@test.com", "password": "adminpass123"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("access", response.data)
        self.assertIn("refresh", response.data)

    def test_user_and_ride_event_crud(self):
        self._auth(self.admin)

        user_resp = self.client.post(
            "/api/users/",
            {
                "role": "rider",
                "first_name": "New",
                "last_name": "User",
                "email": "new@test.com",
                "phone_number": "555",
                "password": "newpass123",
            },
            format="json",
        )
        self.assertEqual(user_resp.status_code, status.HTTP_201_CREATED)

        event_resp = self.client.post(
            "/api/ride-events/",
            {
                "id_ride": self.ride_near.id_ride,
                "description": "Status changed to dropoff",
            },
            format="json",
        )
        self.assertEqual(event_resp.status_code, status.HTTP_201_CREATED)
