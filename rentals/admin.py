from django.contrib import admin
from import_export.admin import ExportMixin
from import_export.formats.base_formats import XLSX
from simple_history.admin import SimpleHistoryAdmin

from .models import Resort, Equipment, Rental
from .resources import EquipmentResource


@admin.register(Equipment)
class EquipmentAdmin(ExportMixin, SimpleHistoryAdmin):
    """Управление оборудованием, историей и экспортом."""

    resource_classes = [EquipmentResource]
    formats = [XLSX]
    history_list_display = ["daily_rate"]

    def get_export_queryset(self, request):
        queryset = super().get_export_queryset(request)
        return queryset.select_related("resort").order_by("id")


admin.site.register(Resort)
admin.site.register(Rental)