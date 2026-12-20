from django.conf import settings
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
    max_days = models.PositiveSmallIntegerField()
    kind = models.CharField(max_length=20, choices=Kind.choices)
    daily_rate = models.DecimalField(max_digits=10, decimal_places=2)
    retired = models.BooleanField(default=False)

    history = HistoricalRecords()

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
    days = models.PositiveSmallIntegerField()

    def __str__(self):
        return f"{self.equipment} — {self.days} дн."