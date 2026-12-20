"""Конфигурация приложения аренды."""

from django.apps import AppConfig


class RentalsConfig(AppConfig):
    """Конфигурация приложения Rentals."""
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'rentals'
