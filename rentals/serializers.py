"""Сериализация и валидация данных API."""

from django.core.exceptions import ValidationError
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


class EquipmentRateSerializer(serializers.ModelSerializer):
    """Сериализатор изменения тарифа."""

    class Meta:
        model = Equipment
        fields = ("id", "daily_rate")
        read_only_fields = ("id",)


class RentalSerializer(serializers.ModelSerializer):
    """Сериализатор аренды."""

    days = serializers.IntegerField(min_value=1)

    class Meta:
        model = Rental
        fields = ("id", "equipment", "owner", "days")
        read_only_fields = ("id", "owner")

    def validate(self, attrs):
        rental = Rental(
            equipment=attrs["equipment"],
            days=attrs["days"],
        )

        try:
            rental.clean()
        except ValidationError as error:
            raise serializers.ValidationError(
                error.message_dict
            ) from error

        return attrs


class RentalFromEquipmentSerializer(RentalSerializer):
    """Создание аренды оборудования, указанного в URL."""

    equipment = serializers.PrimaryKeyRelatedField(read_only=True)

    def validate(self, attrs):
        attrs["equipment"] = self.context["view"].get_object()
        return super().validate(attrs)
