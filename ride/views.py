from datetime import timedelta

from django.utils import timezone
from django.db.models import Prefetch

from rest_framework.viewsets import ModelViewSet
from rest_framework.permissions import IsAuthenticated

from .models import Ride
from ride_events.models import RideEvent
from .serializers import RideSerializer


class RideViewSet(ModelViewSet):
    serializer_class = RideSerializer
    permission_classes = [
        IsAuthenticated
    ]


    def get_queryset(self):

        last_24_hours = (
            timezone.now() - timedelta(hours=24)
        )


        queryset = (
            Ride.objects
            .select_related(
                "id_rider",
                "id_driver"
            )
            .prefetch_related(
                Prefetch(
                    "ride_events",
                    queryset=RideEvent.objects.filter(
                        created_at__gte=last_24_hours
                    ),
                    to_attr="todays_ride_events"
                )
            )
        )


        return queryset