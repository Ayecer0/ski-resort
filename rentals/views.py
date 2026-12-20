from rest_framework import mixins, viewsets
from rest_framework.authentication import SessionAuthentication
from rest_framework.permissions import AllowAny, IsAuthenticated

from .models import Equipment, Rental
from .pagination import EquipmentPagination
from .serializers import EquipmentSerializer, RentalSerializer


class EquipmentViewSet(viewsets.ReadOnlyModelViewSet):
    """API каталога оборудования."""

    queryset = Equipment.objects.select_related("resort").order_by("name", "id")
    serializer_class = EquipmentSerializer
    permission_classes = [AllowAny]
    pagination_class = EquipmentPagination


class RentalViewSet(
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    mixins.CreateModelMixin,
    mixins.DestroyModelMixin,
    viewsets.GenericViewSet,
):
    """API личных аренд пользователя."""

    serializer_class = RentalSerializer
    authentication_classes = [SessionAuthentication]
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Rental.objects.filter(owner=self.request.user)

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)