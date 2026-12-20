"""Маршруты приложения аренды."""

from django.urls import path
from rest_framework.routers import DefaultRouter

from .views import (
    EquipmentViewSet,
    EquipmentRateView,
    RentalViewSet,
)


router = DefaultRouter()
router.register("equipment", EquipmentViewSet)
router.register("rentals", RentalViewSet, basename="rental")

urlpatterns = [
    path(
        "admin/equipment/<int:pk>/rate/",
        EquipmentRateView.as_view(),
        name="equipment-rate",
    ),
] + router.urls
