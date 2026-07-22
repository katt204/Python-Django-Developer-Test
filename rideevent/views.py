from rest_framework.viewsets import ModelViewSet
from rest_framework.permissions import IsAuthenticated

from .models import RideEvent
from .serializers import RideEventSerializer


class RideEventViewSet(ModelViewSet):

    queryset = RideEvent.objects.all()

    serializer_class = RideEventSerializer

    permission_classes = [
        IsAuthenticated
    ]