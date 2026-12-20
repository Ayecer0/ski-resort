"""Тесты бизнес-правил."""

from decimal import Decimal

from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Resort, Equipment, Rental


class BusinessRulesTests(APITestCase):
    """Проверка дополнительных бизнес-правил."""

    @classmethod
    def setUpTestData(cls):
        user_model = get_user_model()

        cls.user = user_model.objects.create_user(
            username="anna",
            password="TestAnna2026",
        )

        cls.admin = user_model.objects.create_superuser(
            username="admin",
            password="TestAdmin2026",
        )

        resort = Resort.objects.create(name="Роза Хутор")

        cls.equipment = Equipment.objects.create(
            name="Горные лыжи",
            resort=resort,
            max_days=5,
            kind="ski",
            daily_rate=1500,
        )

        cls.retired_equipment = Equipment.objects.create(
            name="Старые лыжи",
            resort=resort,
            max_days=5,
            kind="ski",
            daily_rate=1000,
            retired=True,
        )

    def test_retired_equipment_cannot_be_rented(self):
        """Проверяет запрет аренды списанного оборудования."""
        self.client.force_login(self.user)

        response = self.client.post("/api/rentals/", {
            "equipment": self.equipment.pk,
            "days": 2,
        })

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        response = self.client.post("/api/rentals/", {
            "equipment": self.retired_equipment.pk,
            "days": 2,
        })

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("equipment", response.data)
        self.assertEqual(Rental.objects.count(), 1)
        self.assertEqual(Rental.objects.get().equipment, self.equipment)

    def test_daily_rate_must_be_positive(self):
        """Проверяет положительный тариф."""
        self.client.force_login(self.admin)

        url = f"/api/admin/equipment/{self.equipment.pk}/rate/"

        response = self.client.patch(url, {
            "daily_rate": "1800.00",
        })

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        for rate in ("0.00", "-100.00"):
            response = self.client.patch(url, {
                "daily_rate": rate,
            })

            self.assertEqual(
                response.status_code,
                status.HTTP_400_BAD_REQUEST,
            )
            self.assertIn("daily_rate", response.data)

        self.equipment.refresh_from_db()

        self.assertEqual(
            self.equipment.daily_rate,
            Decimal("1800.00"),
        )
        self.assertEqual(Equipment.objects.count(), 2)

    def test_only_admin_can_change_rate(self):
        """Проверяет права изменения тарифа."""
        url = f"/api/admin/equipment/{self.equipment.pk}/rate/"

        response = self.client.patch(url, {"daily_rate": "2000.00"})

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

        self.client.force_login(self.user)

        response = self.client.patch(url, {"daily_rate": "2000.00"})

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

        self.equipment.refresh_from_db()

        self.assertEqual(
            self.equipment.daily_rate,
            Decimal("1500.00"),
        )
