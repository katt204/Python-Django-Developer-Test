from rest_framework import serializers
from .models import Ride
from user.serializers import UserSerializer
from rideevent.serializers import RideEventSerializer

class RideSerializer(serializers.ModelSerializer):

    rider = UserSerializer(
        source="id_rider"
    )

    driver = UserSerializer(
        source="id_driver"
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
            "rider",
            "driver",
            "pickup_latitude",
            "pickup_longitude",
            "dropoff_latitude",
            "dropoff_longitude",
            "pickup_time",
            "todays_ride_events",
        ]