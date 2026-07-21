from django.db import models
from users.models import User


class Ride(models.Model):

    STATUS_CHOICES = [
        ("en-route", "En Route"),
        ("pickup", "Pickup"),
        ("dropoff", "Dropoff"),
    ]


    id_ride = models.AutoField(
        primary_key=True
    )


    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        db_index=True
    )


    id_rider = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="rider_rides",
        db_column="id_rider"
    )


    id_driver = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="driver_rides",
        db_column="id_driver",
        null=True,
        blank=True
    )


    pickup_latitude = models.FloatField()

    pickup_longitude = models.FloatField()


    dropoff_latitude = models.FloatField()

    dropoff_longitude = models.FloatField()


    pickup_time = models.DateTimeField(
        db_index=True
    )


    class Meta:
        db_table = "rides"


    def __str__(self):
        return f"Ride {self.id_ride}"