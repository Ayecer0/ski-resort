from import_export import fields, resources, widgets

from .models import Equipment


class EquipmentResource(resources.ModelResource):
    """Ресурс для экспорта оборудования."""

    resort_name = fields.Field(
        column_name="Курорт",
    )

    kind_name = fields.Field(
        column_name="Тип оборудования",
    )

    daily_rate = fields.Field(
        attribute="daily_rate",
        column_name="Тариф за день, руб.",
        widget=widgets.DecimalWidget(),
    )

    class Meta:
        model = Equipment
        fields = (
            "id",
            "name",
            "resort_name",
            "kind_name",
            "daily_rate",
            "max_days",
            "retired",
        )
        export_order = fields

    def dehydrate_resort_name(self, equipment):
        return equipment.resort.name

    def dehydrate_kind_name(self, equipment):
        return equipment.get_kind_display()