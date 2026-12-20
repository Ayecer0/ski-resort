"""Фильтры каталога оборудования."""

from django_filters import rest_framework as filters

from .models import Equipment


class EquipmentFilter(filters.FilterSet):
    """Фильтрация каталога оборудования."""

    resort = filters.NumberFilter(field_name="resort_id")
    kind = filters.CharFilter(field_name="kind")
    rate_max = filters.NumberFilter(
        field_name="daily_rate",
        lookup_expr="lte",
    )
    max_days = filters.NumberFilter(field_name="max_days")
    retired = filters.BooleanFilter(field_name="retired")

    class Meta:
        model = Equipment
        fields = (
            "resort",
            "kind",
            "rate_max",
            "max_days",
            "retired",
        )
