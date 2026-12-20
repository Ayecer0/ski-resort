"""Основные тесты API аренды."""

from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Resort, Equipment, Rental


class RentalAPITests(APITestCase):
    """Тестирование API аренды оборудования."""

    @classmethod
    def setUpTestData(cls):
        user_model = get_user_model()

        cls.anna = user_model.objects.create_user(
            username="anna",
            password="TestAnna2026",
        )

        cls.boris = user_model.objects.create_user(
            username="boris",
            password="TestBoris2026",
        )

        resort = Resort.objects.create(name="Роза Хутор")

        cls.equipment = Equipment.objects.create(
            name="Лыжи",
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

    def test_create_rental(self):
        """Проверяет успешное создание аренды."""
        self.client.force_login(self.anna)

        response = self.client.post("/api/rentals/", {
            "equipment": self.equipment.pk,
            "days": 3,
        })

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Rental.objects.count(), 1)
        self.assertEqual(Rental.objects.get().owner, self.anna)

    def test_invalid_rental_days(self):
        """Проверяет ограничения срока аренды."""
        self.client.force_login(self.anna)

        url = "/api/rentals/"

        response = self.client.post(url, {
            "equipment": self.equipment.pk,
            "days": 3,
        })

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        for days in (0, 4):
            response = self.client.post(url, {
                "equipment": self.equipment.pk,
                "days": days,
            })

            self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
            self.assertIn("days", response.data)

        self.assertEqual(Rental.objects.count(), 1)
        self.assertEqual(Rental.objects.get().days, 3)

    def test_guest_cannot_create_rental(self):
        """Проверяет запрет аренды для гостя."""
        response = self.client.post("/api/rentals/", {
            "equipment": self.equipment.pk,
            "days": 2,
        })

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(Rental.objects.count(), 0)

    def test_user_sees_only_own_rentals(self):
        """Проверяет разделение записей."""
        own_rental = Rental.objects.create(
            equipment=self.equipment,
            owner=self.anna,
            days=2,
        )

        Rental.objects.create(
            equipment=self.equipment,
            owner=self.boris,
            days=1,
        )

        self.client.force_login(self.anna)

        response = self.client.get("/api/rentals/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["id"], own_rental.pk)
        self.assertEqual(Rental.objects.count(), 2)

    def test_different_equipment_limits(self):
        """Проверяет разные лимиты аренды."""
        self.client.force_login(self.anna)

        response = self.client.post("/api/rentals/", {
            "equipment": self.equipment.pk,
            "days": 4,
        })

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

        response = self.client.post("/api/rentals/", {
            "equipment": self.long_equipment.pk,
            "days": 4,
        })

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Rental.objects.count(), 1)
        self.assertEqual(
            Rental.objects.get().equipment,
            self.long_equipment,
        )
