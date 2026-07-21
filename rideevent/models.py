from django.db import models
from ride.models import Ride


class RideEvent(models.Model):

    id_ride_event = models.AutoField(
        primary_key=True
    )


    id_ride = models.ForeignKey(
        Ride,
        on_delete=models.CASCADE,
        related_name="ride_events",
        db_column="id_ride"
    )


    description = models.CharField(
        max_length=255
    )


    created_at = models.DateTimeField(
        auto_now_add=True,
        db_index=True
    )


    class Meta:
        db_table = "ride_events"

        indexes = [
            models.Index(
                fields=[
                    "id_ride",
                    "created_at"
                ]
            )
        ]


    def __str__(self):
        return self.description