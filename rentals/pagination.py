"""Пагинация каталога."""

from rest_framework.pagination import PageNumberPagination


class EquipmentPagination(PageNumberPagination):
    """Пагинация каталога оборудования."""

    page_size = 10
