from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed

from .models import User


class CustomAuthentication(BaseAuthentication):

    def authenticate(self, request):

        user_id = request.headers.get(
            "X-USER-ID"
        )

        if not user_id:
            return None


        try:
            user = User.objects.get(
                id_user=user_id
            )

        except User.DoesNotExist:
            raise AuthenticationFailed(
                "Invalid user"
            )


        return (user, None)