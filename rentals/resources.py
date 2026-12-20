"""Ресурсы экспорта оборудования."""

from import_export import fields, resources, widgets

from .models import Equipment


class EquipmentResource(resources.ModelResource):
    """Ресурс для экспорта оборудования."""

    id = fields.Field(
        attribute="id",
        column_name="ID",
        widget=widgets.IntegerWidget(coerce_to_string=False),
    )

    name = fields.Field(
        attribute="name",
        column_name="Название оборудования",
    )

    resort_name = fields.Field(column_name="Курорт")
    kind_name = fields.Field(column_name="Тип оборудования")

    daily_rate = fields.Field(
        attribute="daily_rate",
        column_name="Тариф за день, руб.",
        widget=widgets.DecimalWidget(coerce_to_string=False),
    )

    max_days = fields.Field(
        attribute="max_days",
        column_name="Максимальный срок, дн.",
        widget=widgets.IntegerWidget(coerce_to_string=False),
    )

    status_name = fields.Field(column_name="Статус")

    class Meta:
        """Параметры ресурса экспорта."""
        model = Equipment
        fields = (
            "id",
            "name",
            "resort_name",
            "kind_name",
            "daily_rate",
            "max_days",
            "status_name",
        )
        export_order = fields

    def dehydrate_resort_name(self, equipment):
        """Возвращает название курорта."""
        return equipment.resort.name

    def dehydrate_kind_name(self, equipment):
        """Возвращает читаемый тип оборудования."""
        return equipment.get_kind_display()

    def dehydrate_status_name(self, equipment):
        """Возвращает статус оборудования."""
        if equipment.retired:
            return "Списано"

        return "Доступно для проката"
