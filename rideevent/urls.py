from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import RideEventViewSet

router = DefaultRouter()
router.register("ride-events", RideEventViewSet, basename="ride-events")

urlpatterns = [
    path("", include(router.urls)),
]
