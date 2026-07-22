from django.contrib import admin

from .models import Ride


@admin.register(Ride)
class RideAdmin(admin.ModelAdmin):
    list_display = (
        "id_ride",
        "status",
        "id_rider",
        "id_driver",
        "pickup_time",
    )
    list_filter = ("status",)
    search_fields = ("id_rider__email", "id_driver__email")
    raw_id_fields = ("id_rider", "id_driver")
