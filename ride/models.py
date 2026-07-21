from django.db import models

# Create your models here.
class Ride(models.Model):
    STATUS_CHOICES = [
        ("en-route", "En Route"),
        ("pickup", "Pickup"),
        ("dropoff", "Dropoff"),
    ]

    id_ride = models.AutoField(primary_key=True)

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="en-route"
    )

    id_rider = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="rides_as_rider",
        db_column="id_rider"
    )

    id_driver = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="rides_as_driver",
        db_column="id_driver",
        null=True,
        blank=True
    )

    pickup_latitude = models.FloatField()

    pickup_longitude = models.FloatField()

    dropoff_latitude = models.FloatField()

    dropoff_longitude = models.FloatField()

    pickup_time = models.DateTimeField()

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "rides"

    def __str__(self):
        return f"Ride {self.id_ride} - {self.status}"