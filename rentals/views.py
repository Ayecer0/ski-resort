from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import mixins, viewsets
from rest_framework.authentication import SessionAuthentication
from rest_framework.decorators import action
from rest_framework.filters import SearchFilter
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

from .filters import EquipmentFilter
from .models import Equipment, Rental
from .pagination import EquipmentPagination
from .serializers import EquipmentSerializer, RentalSerializer


class EquipmentViewSet(viewsets.ReadOnlyModelViewSet):
    """API каталога оборудования."""

    queryset = Equipment.objects.select_related("resort").order_by("name", "id")
    serializer_class = EquipmentSerializer
    permission_classes = [AllowAny]
    pagination_class = EquipmentPagination
    filter_backends = [DjangoFilterBackend, SearchFilter]
    filterset_class = EquipmentFilter
    search_fields = ["name"]

    @action(methods=["GET"], detail=False, url_path="short-term")
    def short_term(self, request):
        """Оборудование с максимальным сроком аренды до трёх дней."""

        queryset = self.filter_queryset(self.get_queryset())
        queryset = queryset.filter(max_days__lte=3)

        page = self.paginate_queryset(queryset)

        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)

        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)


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