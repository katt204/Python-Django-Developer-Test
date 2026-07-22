from rest_framework import serializers

from .models import Ride
from user.models import User
from user.serializers import UserSerializer
from rideevent.serializers import RideEventSerializer


class RideSerializer(serializers.ModelSerializer):

    # Display user information in GET
    rider = UserSerializer(
        source="id_rider",
        read_only=True
    )

    driver = UserSerializer(
        source="id_driver",
        read_only=True
    )


    # Select user IDs in POST/PUT/PATCH
    id_rider = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.all(),
        write_only=True
    )

    id_driver = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.all(),
        write_only=True
    )


    todays_ride_events = RideEventSerializer(
        many=True,
        read_only=True
    )


    class Meta:
        model = Ride

        fields = [
            "id_ride",

            "status",

            # GET nested
            "rider",
            "driver",

            # POST IDs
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