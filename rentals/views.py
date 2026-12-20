"""Представления REST API."""

from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import generics, mixins, status, viewsets
from rest_framework.authentication import SessionAuthentication
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError
from rest_framework.filters import SearchFilter
from rest_framework.permissions import (
    AllowAny,
    DjangoModelPermissions,
    IsAdminUser,
    IsAuthenticated,
)
from rest_framework.response import Response

from .filters import EquipmentFilter
from .models import Equipment, Rental
from .pagination import EquipmentPagination
from .serializers import (
    EquipmentSerializer,
    EquipmentRateSerializer,
    RentalSerializer,
    RentalFromEquipmentSerializer,
)


class EquipmentViewSet(viewsets.ReadOnlyModelViewSet):
    """API каталога оборудования."""

    queryset = Equipment.objects.select_related("resort").order_by("name", "id")
    serializer_class = EquipmentSerializer
    permission_classes = [AllowAny]
    pagination_class = EquipmentPagination
    filter_backends = [DjangoFilterBackend, SearchFilter]
    filterset_class = EquipmentFilter
    search_fields = ["name"]

    def get_queryset(self):
        """Ручная фильтрация по параметрам запроса."""

        queryset = super().get_queryset()

        if self.action not in ("list", "short_term"):
            return queryset

        min_days = self.request.query_params.get("min_days")

        if min_days is not None:
            try:
                min_days = int(min_days)
            except ValueError as exc:
                raise ValidationError(
                    {"min_days": "Введите целое положительное число."}
                ) from exc

            if min_days < 1:
                raise ValidationError(
                    {"min_days": "Значение должно быть больше нуля."}
                )

            queryset = queryset.filter(max_days__gte=min_days)

        return queryset

    @action(methods=["GET"], detail=False, url_path="short-term")
    def short_term(self, request):
        """Комплекты с максимальным сроком до трёх дней."""

        queryset = self.filter_queryset(self.get_queryset())
        queryset = queryset.filter(max_days__lte=3)

        page = self.paginate_queryset(queryset)

        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)

        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)

    @action(
        methods=["POST"],
        detail=True,
        url_path="create-rentals",
        serializer_class=RentalFromEquipmentSerializer,
        authentication_classes=[SessionAuthentication],
        permission_classes=[IsAuthenticated],
    )
    def create_rentals(self, request, **_kwargs):
        """Создание аренды выбранного оборудования."""

        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(owner=request.user)

        return Response(
            serializer.data,
            status=status.HTTP_201_CREATED,
        )


class EquipmentByResortView(generics.ListAPIView):
    """Фильтрация оборудования по параметру URL."""

    serializer_class = EquipmentSerializer
    permission_classes = [AllowAny]
    pagination_class = EquipmentPagination

    def get_queryset(self):
        resort_id = self.kwargs["resort_id"]

        return (
            Equipment.objects.select_related("resort")
            .filter(resort_id=resort_id)
            .order_by("name", "id")
        )


class EquipmentRateView(generics.RetrieveUpdateAPIView):
    """Изменение тарифа администратором."""

    queryset = Equipment.objects.all()
    serializer_class = EquipmentRateSerializer
    authentication_classes = [SessionAuthentication]
    permission_classes = [IsAdminUser, DjangoModelPermissions]
    http_method_names = ["get", "patch", "head", "options"]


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