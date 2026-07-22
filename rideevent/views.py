from rest_framework.viewsets import ModelViewSet

from user.permissions import IsAdminRole

from .models import RideEvent
from .serializers import RideEventSerializer


class RideEventViewSet(ModelViewSet):
    queryset = RideEvent.objects.select_related("id_ride").all().order_by("-created_at")
    serializer_class = RideEventSerializer
    permission_classes = [IsAdminRole]
    filterset_fields = ["id_ride"]
