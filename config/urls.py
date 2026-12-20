"""Маршруты Django-проекта."""

from django.contrib import admin
from django.urls import include, path

from rentals.views import EquipmentByResortView


urlpatterns = [
    path("admin/", admin.site.urls),
    path(
        "api/resorts/<int:resort_id>/equipment/",
        EquipmentByResortView.as_view(),
        name="equipment-by-resort",
    ),
    path("api/", include("rentals.urls")),
    path("api-auth/", include("rest_framework.urls")),
]