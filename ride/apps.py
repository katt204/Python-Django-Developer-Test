import math

from django.apps import AppConfig
from django.db.backends.signals import connection_created
from django.dispatch import receiver


@receiver(connection_created)
def register_sqlite_math_functions(sender, connection, **kwargs):
    """Enable Haversine SQL helpers when using SQLite."""
    if connection.vendor != "sqlite":
        return

    connection.connection.create_function("acos", 1, math.acos)
    connection.connection.create_function("cos", 1, math.cos)
    connection.connection.create_function("sin", 1, math.sin)
    connection.connection.create_function("radians", 1, math.radians)


class RideConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "ride"

    def ready(self):
        # Ensure the signal handler is registered when the app loads.
        pass
