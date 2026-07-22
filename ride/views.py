from datetime import timedelta
from math import radians

from django.db.models import F, FloatField, Prefetch, Value
from django.db.models.expressions import ExpressionWrapper
from django.db.models.functions import ACos, Cos, Radians, Sin
from django.utils import timezone
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.exceptions import ValidationError
from rest_framework.filters import OrderingFilter
from rest_framework.viewsets import ModelViewSet

from rideevent.models import RideEvent
from user.permissions import IsAdminRole

from .filters import RideFilter
from .models import Ride
from .serializers import RideSerializer


class RideOrderingFilter(OrderingFilter):
    """
    Supports ordering by pickup_time and by distance to a provided GPS point.

    Distance sorting is computed in the database so ORDER BY + pagination
    stay efficient on a large rides table.
    """

    ordering_fields = ["pickup_time", "distance"]
    ordering_description = (
        "Order by pickup_time or distance. "
        "For distance, pass lat and lng query params."
    )

    def filter_queryset(self, request, queryset, view):
        ordering = self.get_ordering(request, queryset, view)

        if not ordering:
            return queryset

        if any(field.lstrip("-") == "distance" for field in ordering):
            queryset = self._annotate_distance(request, queryset)

        return queryset.order_by(*ordering)

    def _annotate_distance(self, request, queryset):
        try:
            lat = float(request.query_params["lat"])
            lng = float(request.query_params["lng"])
        except (KeyError, TypeError, ValueError) as exc:
            raise ValidationError(
                {
                    "detail": (
                        "Sorting by distance requires numeric 'lat' and 'lng' "
                        "query parameters."
                    )
                }
            ) from exc

        # Haversine distance in kilometers, evaluated in SQL.
        lat_rad = radians(lat)
        lng_rad = radians(lng)

        distance = ExpressionWrapper(
            Value(6371.0)
            * ACos(
                Cos(Value(lat_rad))
                * Cos(Radians(F("pickup_latitude")))
                * Cos(Radians(F("pickup_longitude")) - Value(lng_rad))
                + Sin(Value(lat_rad)) * Sin(Radians(F("pickup_latitude")))
            ),
            output_field=FloatField(),
        )

        return queryset.annotate(distance=distance)


class RideViewSet(ModelViewSet):
    serializer_class = RideSerializer
    permission_classes = [IsAdminRole]
    filter_backends = [DjangoFilterBackend, RideOrderingFilter]
    filterset_class = RideFilter
    ordering_fields = ["pickup_time", "distance"]
    ordering = ["-pickup_time"]

    def get_queryset(self):
        last_24_hours = timezone.now() - timedelta(hours=24)

        return (
            Ride.objects.select_related("id_rider", "id_driver")
            .prefetch_related(
                Prefetch(
                    "ride_events",
                    queryset=RideEvent.objects.filter(
                        created_at__gte=last_24_hours
                    ).order_by("-created_at"),
                    to_attr="todays_ride_events",
                )
            )
            .all()
        )
