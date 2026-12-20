"""Тесты дополнительных действий API."""

from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Resort, Equipment, Rental


class EquipmentActionsTests(APITestCase):
    """Тестирование дополнительных действий API."""

    @classmethod
    def setUpTestData(cls):
        cls.user = get_user_model().objects.create_user(
            username="anna",
            password="TestAnna2026",
        )

        resort = Resort.objects.create(name="Роза Хутор")

        cls.short_equipment = Equipment.objects.create(
            name="Горные лыжи",
            resort=resort,
            max_days=3,
            kind="ski",
            daily_rate=1500,
        )

        cls.long_equipment = Equipment.objects.create(
            name="Сноуборд",
            resort=resort,
            max_days=7,
            kind="snowboard",
            daily_rate=2000,
        )

    def test_short_term_action(self):
        """Проверяет краткосрочный прокат."""
        response = self.client.get("/api/equipment/short-term/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 1)
        self.assertEqual(
            response.data["results"][0]["id"],
            self.short_equipment.pk,
        )

    def test_create_rental_action(self):
        """Проверяет создание аренды через action."""
        self.client.force_login(self.user)

        url = f"/api/equipment/{self.short_equipment.pk}/create-rentals/"

        response = self.client.post(url, {
            "days": 2,
        })

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Rental.objects.count(), 1)

        rental = Rental.objects.get()

        self.assertEqual(rental.owner, self.user)
        self.assertEqual(rental.equipment, self.short_equipment)
        self.assertEqual(rental.days, 2)

    def test_both_routes_require_login(self):
        """Проверяет авторизацию обоих маршрутов."""
        url = f"/api/equipment/{self.short_equipment.pk}/create-rentals/"

        response = self.client.post(url, {"days": 2})
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

        response = self.client.post("/api/rentals/", {
            "equipment": self.short_equipment.pk,
            "days": 2,
        })

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(Rental.objects.count(), 0)

    def test_both_routes_validate_days(self):
        """Проверяет общую валидацию маршрутов."""
        self.client.force_login(self.user)

        url = f"/api/equipment/{self.short_equipment.pk}/create-rentals/"

        action_response = self.client.post(url, {"days": 4})

        regular_response = self.client.post("/api/rentals/", {
            "equipment": self.short_equipment.pk,
            "days": 4,
        })

        self.assertEqual(
            action_response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )
        self.assertEqual(
            regular_response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )
        self.assertEqual(action_response.data, regular_response.data)
        self.assertEqual(Rental.objects.count(), 0)

    def test_equipment_is_taken_from_url(self):
        """Проверяет получение оборудования из URL."""
        self.client.force_login(self.user)

        url = f"/api/equipment/{self.short_equipment.pk}/create-rentals/"

        response = self.client.post(url, {
            "equipment": self.long_equipment.pk,
            "days": 2,
        })

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(
            Rental.objects.get().equipment,
            self.short_equipment,
        )
