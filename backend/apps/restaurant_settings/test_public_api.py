import base64
import tempfile
from pathlib import Path

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from rest_framework.test import APIClient

from apps.restaurant_settings.models import RestaurantSettings


PNG_1X1 = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR4nGP4z8DwHwAFAAH/iZk9HQAAAABJRU5ErkJggg=="
)


class PublicRestaurantInfoAPITests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.url = "/api/v1/restaurant/public-info/"

    def test_endpoint_is_available_without_authentication(self):
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 200)

    def test_response_contains_only_public_fields(self):
        restaurant = RestaurantSettings.get_solo()
        restaurant.restaurant_name = "GAIA ROOTS"
        restaurant.address = "Demo Street, Tehran"
        restaurant.phone = "+982100000000"
        restaurant.email = "hello@gaiaroots.test"
        restaurant.orders_enabled = True
        restaurant.timezone = "Asia/Tehran"
        restaurant.save()

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["restaurant_name"], "GAIA ROOTS")
        self.assertEqual(response.data["address"], "Demo Street, Tehran")
        self.assertEqual(response.data["phone"], "+982100000000")
        self.assertEqual(response.data["email"], "hello@gaiaroots.test")
        self.assertNotIn("orders_enabled", response.data)
        self.assertNotIn("opening_time", response.data)
        self.assertNotIn("closing_time", response.data)
        self.assertNotIn("timezone", response.data)

    def test_empty_profile_returns_successful_response(self):
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["restaurant_name"], "")
        self.assertEqual(response.data["address"], "")
        self.assertIsNone(response.data["logo"])
        self.assertIsNone(response.data["hero_image"])
        self.assertIsNone(response.data["about_image"])

    def test_uploaded_image_is_returned_as_absolute_url(self):
        with tempfile.TemporaryDirectory() as media_dir:
            with override_settings(MEDIA_ROOT=Path(media_dir)):
                restaurant = RestaurantSettings.get_solo()
                restaurant.logo = SimpleUploadedFile(
                    "logo.png",
                    PNG_1X1,
                    content_type="image/png",
                )
                restaurant.save()

                response = self.client.get(self.url)

                self.assertEqual(response.status_code, 200)
                self.assertTrue(
                    response.data["logo"].startswith(
                        "http://testserver/media/restaurant/branding/"
                    )
                )
