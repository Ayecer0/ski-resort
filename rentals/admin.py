"""Настройки административной панели."""

from django.contrib import admin
from django.db.models import Count
from import_export.admin import ExportMixin
from simple_history.admin import SimpleHistoryAdmin

from .export_formats import EquipmentXLSX
from .models import Resort, Equipment, Rental
from .resources import EquipmentResource


class EquipmentInline(admin.TabularInline):
    """Оборудование в карточке курорта."""

    model = Equipment
    extra = 0


@admin.register(Resort)
class ResortAdmin(admin.ModelAdmin):
    """Управление курортами."""

    list_display = ("id", "name")
    search_fields = ("name",)
    inlines = [EquipmentInline]


@admin.register(Equipment)
class EquipmentAdmin(ExportMixin, SimpleHistoryAdmin):
    """Управление оборудованием, историей и экспортом."""

    resource_classes = [EquipmentResource]
    formats = [EquipmentXLSX]
    history_list_display = ["daily_rate"]

    list_display = (
        "id",
        "name",
        "resort",
        "kind",
        "daily_rate",
        "max_days",
        "retired",
        "rental_count",
    )

    search_fields = ("name", "resort__name")

    list_filter = (
        "resort",
        "kind",
        "retired",
    )

    list_select_related = ("resort",)

    fieldsets = (
        (
            "Основная информация",
            {
                "fields": ("name", "resort", "kind"),
            },
        ),
        (
            "Условия проката",
            {
                "fields": ("daily_rate", "max_days", "retired"),
            },
        ),
    )

    def get_queryset(self, request):
        queryset = super().get_queryset(request)
        return queryset.annotate(rentals_total=Count("rentals"))

    @admin.display(
        description="Количество аренд",
        ordering="rentals_total",
    )
    def rental_count(self, obj):
        """Возвращает количество аренд оборудования."""
        return obj.rentals_total

    def get_export_queryset(self, request):
        queryset = super().get_export_queryset(request)
        return queryset.select_related("resort").order_by("id")


@admin.register(Rental)
class RentalAdmin(admin.ModelAdmin):
    """Управление арендой."""

    list_display = ("id", "equipment", "owner", "days")
    search_fields = ("equipment__name", "owner__username")
    list_filter = ("equipment__resort",)
    list_select_related = ("equipment", "owner")
