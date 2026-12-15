import base64
import re
from io import BytesIO

from django.contrib import admin
from django.contrib.auth.models import AnonymousUser
from django.test import RequestFactory, TestCase, override_settings

from PIL import Image

from apps.tables.admin import RestaurantTableAdmin
from apps.tables.models import RestaurantTable


@override_settings(FRONTEND_BASE_URL="http://localhost:8082")
class RestaurantTableQRAdminTests(TestCase):

    def setUp(self):
        self.table = RestaurantTable.objects.create(
            table_number="1",
        )

    def test_rotate_action_generates_downloadable_qr_png(self):
        request = RequestFactory().post("/admin/")
        request.user = AnonymousUser()
        request.session = {}

        model_admin = RestaurantTableAdmin(
            RestaurantTable,
            admin.site,
        )

        response = model_admin.rotate_qr_token(
            request,
            RestaurantTable.objects.filter(pk=self.table.pk),
        )

        self.assertEqual(response.status_code, 200)

        html = response.content.decode()

        self.assertIn("Table 1", html)
        self.assertIn("http://localhost:8082/q/", html)
        self.assertIn('download="table-1-qr.png"', html)

        image_match = re.search(
            r"data:image/png;base64,([A-Za-z0-9+/=]+)",
            html,
        )
        self.assertIsNotNone(image_match)

        image_bytes = base64.b64decode(image_match.group(1))

        with Image.open(BytesIO(image_bytes)) as qr_image:
            self.assertEqual(qr_image.format, "PNG")
            self.assertGreater(qr_image.width, 0)
            self.assertGreater(qr_image.height, 0)

        token_match = re.search(
            r"http://localhost:8082/q/([A-Za-z0-9_-]+)",
            html,
        )
        self.assertIsNotNone(token_match)

        raw_token = token_match.group(1)

        self.table.refresh_from_db()

        self.assertTrue(self.table.matches_qr_token(raw_token))
        self.assertNotEqual(
            self.table.qr_token_digest,
            raw_token,
        )