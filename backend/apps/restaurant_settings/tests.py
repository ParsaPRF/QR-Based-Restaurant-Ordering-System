from datetime import datetime, time
from zoneinfo import ZoneInfo

from django.core.exceptions import ValidationError
from django.test import TestCase

from apps.restaurant_settings.models import RestaurantSettings


class RestaurantSettingsTests(TestCase):
    def setUp(self):
        self.settings = RestaurantSettings.get_solo()
        self.settings.orders_enabled = True
        self.settings.opening_time = time(9, 0)
        self.settings.closing_time = time(18, 0)
        self.settings.timezone = "Asia/Tehran"
        self.settings.save()

    def test_singleton_record_is_created_once(self):
        first = RestaurantSettings.get_solo()
        second = RestaurantSettings.get_solo()

        self.assertEqual(first.pk, 1)
        self.assertEqual(second.pk, first.pk)
        self.assertEqual(RestaurantSettings.objects.count(), 1)

    def test_disabled_switch_blocks_order_intake(self):
        self.settings.orders_enabled = False
        self.settings.save()

        now = datetime(2026, 12, 14, 12, 0, tzinfo=ZoneInfo("Asia/Tehran"))
        self.assertFalse(self.settings.can_accept_new_orders(now))

    def test_accepts_orders_inside_business_hours(self):
        now = datetime(2026, 12, 14, 12, 0, tzinfo=ZoneInfo("Asia/Tehran"))

        self.assertTrue(self.settings.can_accept_new_orders(now))

    def test_opening_time_is_inclusive(self):
        now = datetime(2026, 12, 14, 9, 0, tzinfo=ZoneInfo("Asia/Tehran"))

        self.assertTrue(self.settings.can_accept_new_orders(now))

    def test_closing_time_is_exclusive(self):
        now = datetime(2026, 12, 14, 18, 0, tzinfo=ZoneInfo("Asia/Tehran"))

        self.assertFalse(self.settings.can_accept_new_orders(now))

    def test_utc_timestamp_is_converted_to_restaurant_timezone(self):
        now = datetime(2026, 12, 14, 5, 30, tzinfo=ZoneInfo("UTC"))

        self.assertTrue(self.settings.can_accept_new_orders(now))

    def test_overnight_schedule_is_rejected(self):
        self.settings.opening_time = time(18, 0)
        self.settings.closing_time = time(2, 0)

        with self.assertRaises(ValidationError):
            self.settings.full_clean()

    def test_invalid_timezone_is_rejected(self):
        self.settings.timezone = "Invalid/Timezone"

        with self.assertRaises(ValidationError):
            self.settings.full_clean()

    def test_public_brand_fields_are_saved(self):
        self.settings.restaurant_name = "GAIA ROOTS"
        self.settings.tagline = "Rooted in Nature"
        self.settings.description = "A nature-inspired restaurant."
        self.settings.about_us = "Our story begins with nature."
        self.settings.address = "Test Street, Tehran"
        self.settings.phone = "+982100000000"
        self.settings.email = "hello@gaiaroots.test"
        self.settings.map_url = "https://example.com/map"
        self.settings.save()

        self.settings.refresh_from_db()

        self.assertEqual(self.settings.restaurant_name, "GAIA ROOTS")
        self.assertEqual(self.settings.tagline, "Rooted in Nature")
        self.assertEqual(self.settings.address, "Test Street, Tehran")
        self.assertEqual(self.settings.phone, "+982100000000")
        self.assertEqual(self.settings.email, "hello@gaiaroots.test")

    def test_brand_fields_can_be_empty(self):
        settings = RestaurantSettings.get_solo()

        self.assertEqual(settings.restaurant_name, "")
        self.assertEqual(settings.address, "")
        self.assertEqual(settings.phone, "")

    def test_restaurant_name_is_used_as_string_representation(self):
        self.settings.restaurant_name = "GAIA ROOTS"
        self.settings.save()

        self.assertEqual(str(self.settings), "GAIA ROOTS")
