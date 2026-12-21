import base64
import tempfile
from pathlib import Path

from django.contrib.auth import get_user_model
from django.test import override_settings
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from apps.restaurant_settings.models import RestaurantSettings


User = get_user_model()
PNG_1X1 = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR4nGP4z8DwHwAFAAH/iZk9HQAAAABJRU5ErkJggg=="
)


class ManagementRestaurantSettingsAPITests(APITestCase):
    def setUp(self):
        self.url = reverse("management:settings")
        self.settings = RestaurantSettings.get_solo()
        self.manager = User.objects.create_user(
            phone_number="+989121234801",
            staff_role="MANAGER",
        )
        self.client.force_authenticate(user=self.manager)

    def test_manager_can_read_all_editable_settings(self):
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("restaurant_name", response.data)
        self.assertIn("opening_time", response.data)
        self.assertIn("closing_time", response.data)
        self.assertIn("orders_enabled", response.data)
        self.assertIn("timezone", response.data)
        self.assertIn("currently_accepting_orders", response.data)
        self.assertIn("logo_url", response.data)
        self.assertNotIn("logo", response.data)
        self.assertNotIn("clear_logo", response.data)

    def test_manager_can_update_brand_contact_and_operational_fields(self):
        response = self.client.patch(
            self.url,
            {
                "restaurant_name": "GAIA ROOTS",
                "tagline": "GOOD FOOD. DEEPER ROOTS.",
                "phone": "+982100000000",
                "email": "hello@gaiaroots.test",
                "address": "Demo Street, Tehran",
                "opening_time": "08:30",
                "closing_time": "22:30",
                "orders_enabled": False,
                "timezone": "Asia/Tehran",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.settings.refresh_from_db()
        self.assertEqual(self.settings.restaurant_name, "GAIA ROOTS")
        self.assertEqual(self.settings.phone, "+982100000000")
        self.assertEqual(str(self.settings.opening_time), "08:30:00")
        self.assertFalse(self.settings.orders_enabled)

    def test_customer_cannot_read_or_update_settings(self):
        customer = User.objects.create_user(phone_number="+989121234802")
        self.client.force_authenticate(user=customer)

        self.assertEqual(self.client.get(self.url).status_code, status.HTTP_403_FORBIDDEN)
        response = self.client.patch(
            self.url,
            {"restaurant_name": "Not allowed"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_operational_staff_cannot_update_settings(self):
        for index, role in enumerate(("KITCHEN", "SERVICE"), start=803):
            staff = User.objects.create_user(
                phone_number=f"+989121234{index}",
                staff_role=role,
            )
            self.client.force_authenticate(user=staff)
            response = self.client.patch(
                self.url,
                {"orders_enabled": True},
                format="json",
            )
            self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_inactive_manager_cannot_update_settings(self):
        self.manager.is_active = False
        self.manager.save(update_fields=["is_active"])
        self.client.force_authenticate(user=self.manager)

        response = self.client.patch(
            self.url,
            {"orders_enabled": True},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_invalid_timezone_is_rejected_without_saving(self):
        response = self.client.patch(
            self.url,
            {"timezone": "Invalid/Timezone"},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.settings.refresh_from_db()
        self.assertEqual(self.settings.timezone, "Asia/Tehran")

    def test_overnight_or_reversed_schedule_is_rejected(self):
        response = self.client.patch(
            self.url,
            {"opening_time": "22:00", "closing_time": "06:00"},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.settings.refresh_from_db()
        self.assertEqual(str(self.settings.opening_time), "09:00:00")
        self.assertEqual(str(self.settings.closing_time), "23:00:00")

    def test_manager_can_upload_and_clear_brand_images(self):
        with tempfile.TemporaryDirectory() as media_dir:
            with override_settings(MEDIA_ROOT=Path(media_dir)):
                upload = self.client.patch(
                    self.url,
                    {"logo": self._image("logo.png")},
                    format="multipart",
                )
                self.assertEqual(upload.status_code, status.HTTP_200_OK)
                self.assertTrue(upload.data["logo_url"].endswith(".png"))

                clear = self.client.patch(
                    self.url,
                    {"clear_logo": "true"},
                    format="multipart",
                )
                self.assertEqual(clear.status_code, status.HTTP_200_OK)
                self.assertIsNone(clear.data["logo_url"])

    def test_public_endpoint_contract_remains_public_only(self):
        response = self.client.get("/api/v1/restaurant/public-info/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertNotIn("orders_enabled", response.data)
        self.assertNotIn("opening_time", response.data)
        self.assertNotIn("closing_time", response.data)
        self.assertNotIn("timezone", response.data)

    def _image(self, name):
        from django.core.files.uploadedfile import SimpleUploadedFile

        return SimpleUploadedFile(name, PNG_1X1, content_type="image/png")
