"""Модели базы данных."""

from decimal import Decimal

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models
from simple_history.models import HistoricalRecords


class Resort(models.Model):
    """Горнолыжный курорт."""

    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name


class Equipment(models.Model):
    """Оборудование для проката."""

    class Kind(models.TextChoices):
        """Допустимые типы оборудования."""
        SKI = "ski", "Лыжи"
        SNOWBOARD = "snowboard", "Сноуборд"
        BOOTS = "boots", "Ботинки"
        HELMET = "helmet", "Шлем"

    name = models.CharField(max_length=150)
    resort = models.ForeignKey(
        Resort,
        on_delete=models.PROTECT,
        related_name="equipment",
    )
    max_days = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1)],
    )
    kind = models.CharField(max_length=20, choices=Kind.choices)
    daily_rate = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))],
    )
    retired = models.BooleanField(default=False)

    history = HistoricalRecords()

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(daily_rate__gt=0),
                name="equipment_positive_daily_rate",
            ),
        ]

    def __str__(self):
        return self.name


class Rental(models.Model):
    """Аренда оборудования."""

    equipment = models.ForeignKey(
        Equipment,
        on_delete=models.PROTECT,
        related_name="rentals",
    )
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="rentals",
    )
    days = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1)],
    )

    def clean(self):
        super().clean()

        if self.equipment_id is None or self.days is None:
            return

        try:
            equipment = self.equipment
        except Equipment.DoesNotExist:
            return

        if equipment.retired:
            raise ValidationError({
                "equipment": "Списанное оборудование нельзя арендовать."
            })

        if self.days > equipment.max_days:
            raise ValidationError({
                "days": f"Максимальный срок аренды: {equipment.max_days} дн."
            })

    def __str__(self):
        return f"{self.equipment} — {self.days} дн."
