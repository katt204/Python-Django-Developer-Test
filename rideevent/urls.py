from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import RideEventViewSet


router = DefaultRouter()

router.register(
    "ride-events",
    RideEventViewSet
)


urlpatterns = [
    path(
        "",
        include(router.urls)
    )
]