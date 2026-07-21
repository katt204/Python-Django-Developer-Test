from django.urls import path
from .views import ride_list_page


urlpatterns = [
    path(
        "rides-page/",
        ride_list_page,
        name="ride-page"
    )
]