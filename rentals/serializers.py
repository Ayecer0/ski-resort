from rest_framework import serializers

from .models import Equipment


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