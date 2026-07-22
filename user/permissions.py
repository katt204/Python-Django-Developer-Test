from rest_framework.permissions import BasePermission


class IsAdminRole(BasePermission):
    """Only users with role='admin' may access the API."""

    message = "Admin access required."

    def has_permission(self, request, view):
        user = request.user
        return (
            user
            and user.is_authenticated
            and getattr(user, "role", None) == "admin"
        )
