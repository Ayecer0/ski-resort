from rest_framework import serializers

from .models import Equipment, Rental


class EquipmentSerializer(serializers.ModelSerializer):
    """Сериализатор оборудования."""

    resort_name = serializers.CharField(
        source="resort.name",
        read_only=True,
    )

    class Meta:
        model = Equipment
        fields = (
            "id",
            "name",
            "resort",
            "resort_name",
            "max_days",
            "kind",
            "daily_rate",
            "retired",
        )


class RentalSerializer(serializers.ModelSerializer):
    """Сериализатор аренды."""

    days = serializers.IntegerField(min_value=1)

    class Meta:
        model = Rental
        fields = ("id", "equipment", "owner", "days")
        read_only_fields = ("id", "owner")

    def validate(self, attrs):
        equipment = attrs["equipment"]
        days = attrs["days"]

        if days > equipment.max_days:
            raise serializers.ValidationError({
                "days": (
                    f"Максимальный срок аренды: "
                    f"{equipment.max_days} дн."
                )
            })

        return attrs