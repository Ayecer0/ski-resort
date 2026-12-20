"""Сложные ORM-запросы."""

from django.db.models import Q

from .models import Equipment


def affordable_equipment(resort_id, rate_max):
    """Лыжи или недорогие комплекты на курорте, кроме списанных."""

    return Equipment.objects.filter(
        (Q(kind="ski") | Q(daily_rate__lte=rate_max))
        & Q(resort_id=resort_id)
        & ~Q(retired=True)
    ).order_by("id")


def long_term_equipment(excluded_resort_id):
    """Лыжи или сноуборды с лимитом от трёх дней,
    кроме оборудования выбранного курорта.
    """

    return Equipment.objects.filter(
        (Q(kind="ski") | Q(kind="snowboard"))
        & Q(max_days__gte=3)
        & ~Q(resort_id=excluded_resort_id)
    ).order_by("id")
