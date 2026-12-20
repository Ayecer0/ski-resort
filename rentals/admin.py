from django.contrib import admin
from simple_history.admin import SimpleHistoryAdmin

from .models import Resort, Equipment, Rental


@admin.register(Equipment)
class EquipmentAdmin(SimpleHistoryAdmin):
    """Управление оборудованием и историей изменений."""

    history_list_display = ["daily_rate"]


admin.site.register(Resort)
admin.site.register(Rental)