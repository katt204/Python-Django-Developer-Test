from rest_framework.viewsets import ModelViewSet
from user.permissions import IsAdminRole

from .models import RideEvent
from .serializers import RideEventSerializer


class RideEventViewSet(ModelViewSet):

    queryset = RideEvent.objects.all()

    serializer_class = RideEventSerializer

    permission_classes = [
        IsAdminRole
    ]