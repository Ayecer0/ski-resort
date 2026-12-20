from rest_framework import viewsets
from rest_framework.permissions import AllowAny

from .models import Equipment
from .serializers import EquipmentSerializer


class EquipmentViewSet(viewsets.ReadOnlyModelViewSet):
    """API каталога оборудования."""

    queryset = Equipment.objects.select_related("resort").all()
    serializer_class = EquipmentSerializer
    permission_classes = [AllowAny]