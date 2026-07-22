from rest_framework import serializers

from rideevent.serializers import RideEventSerializer
from user.models import User
from user.serializers import UserPublicSerializer

from .models import Ride


class RideSerializer(serializers.ModelSerializer):
    rider = UserPublicSerializer(source="id_rider", read_only=True)
    driver = UserPublicSerializer(source="id_driver", read_only=True)

    id_rider = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.all(),
        write_only=True,
    )
    id_driver = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.all(),
        write_only=True,
        allow_null=True,
        required=False,
    )

    todays_ride_events = RideEventSerializer(many=True, read_only=True)

    class Meta:
        model = Ride
        fields = [
            "id_ride",
            "status",
            "rider",
            "driver",
            "id_rider",
            "id_driver",
            "pickup_latitude",
            "pickup_longitude",
            "dropoff_latitude",
            "dropoff_longitude",
            "pickup_time",
            "todays_ride_events",
        ]
        read_only_fields = [
            "id_ride",
            "todays_ride_events",
        ]
