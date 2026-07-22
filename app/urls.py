from django.contrib import admin
from django.urls import include, path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from django.shortcuts import redirect

def redirect_to_api(request, path=""):
    return redirect("/api/")

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/auth/login/", TokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("api/auth/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    path("api/", include("user.urls")),
    path("api/", include("ride.urls")),
    path("api/", include("rideevent.urls")),
    path("", redirect_to_api),
    path("<path:path>", redirect_to_api),
]
