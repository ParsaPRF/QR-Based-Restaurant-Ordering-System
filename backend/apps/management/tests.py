from datetime import datetime, time
from zoneinfo import ZoneInfo

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from apps.catalog.models import Category, MenuItem
from apps.management.services import ManagementDashboardService
from apps.orders.models import Order
from apps.restaurant_settings.models import RestaurantSettings
from apps.tables.models import RestaurantTable
from apps.tables.services.sessions import create_table_session


User = get_user_model()


class ManagementDashboardPermissionTests(APITestCase):
    def setUp(self):
        self.url = reverse("management:dashboard")

    def test_active_manager_can_access_without_django_admin_flags(self):
        manager = User.objects.create_user(
            phone_number="+989121234501",
            staff_role="MANAGER",
        )
        self.assertFalse(manager.is_staff)
        self.assertFalse(manager.is_superuser)

        self.client.force_authenticate(user=manager)
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("today_order_count", response.data)

    def test_customer_cannot_access_dashboard(self):
        customer = User.objects.create_user(
            phone_number="+989121234502",
            staff_role="CUSTOMER",
        )
        self.client.force_authenticate(user=customer)

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_kitchen_and_service_cannot_access_dashboard(self):
        for phone_number, role in (
            ("+989121234503", "KITCHEN"),
            ("+989121234506", "SERVICE"),
        ):
            user = User.objects.create_user(
                phone_number=phone_number,
                staff_role=role,
            )
            self.client.force_authenticate(user=user)
            response = self.client.get(self.url)
            self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_inactive_manager_cannot_access_dashboard(self):
        manager = User.objects.create_user(
            phone_number="+989121234504",
            staff_role="MANAGER",
            is_active=False,
        )
        self.client.force_authenticate(user=manager)

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)


class ManagementDashboardServiceTests(TestCase):
    def setUp(self):
        self.restaurant = RestaurantSettings.get_solo()
        self.restaurant.timezone = "Asia/Tehran"
        self.restaurant.orders_enabled = True
        self.restaurant.opening_time = time(9, 0)
        self.restaurant.closing_time = time(23, 0)
        self.restaurant.save()

        self.customer = User.objects.create_user(
            phone_number="+989121234505",
        )
        self.table = RestaurantTable.objects.create(table_number="DASH-1")
        self.session, _ = create_table_session(
            self.table,
            customer=self.customer,
        )

    def _create_order(self, phone_suffix, order_status, created_at, delivered_at=None):
        customer = User.objects.create_user(
            phone_number=f"+98912123{phone_suffix}",
        )
        order = Order.objects.create(
            customer=customer,
            table=self.table,
            table_session=self.session,
            status=order_status,
            subtotal=0,
            total=0,
        )
        Order.objects.filter(pk=order.pk).update(
            created_at=created_at,
            delivered_at=delivered_at,
        )
        return order

    def test_dashboard_uses_restaurant_local_day_and_current_status_counts(self):
        zone = ZoneInfo("Asia/Tehran")
        day_start = datetime(2026, 12, 21, 0, 0, tzinfo=zone)
        now = datetime(2026, 12, 21, 12, 0, tzinfo=zone)

        self._create_order(
            "4506",
            Order.Status.PENDING_PAYMENT,
            day_start.replace(hour=1),
        )
        self._create_order(
            "4507",
            Order.Status.QUEUED,
            day_start.replace(hour=1),
        )
        self._create_order(
            "4508",
            Order.Status.IN_PREPARATION,
            day_start.replace(hour=1),
        )
        self._create_order(
            "4509",
            Order.Status.READY,
            day_start.replace(hour=1),
        )
        self._create_order(
            "4510",
            Order.Status.COMPLETED,
            day_start.replace(day=20, hour=22),
            delivered_at=day_start.replace(hour=10),
        )
        self._create_order(
            "4511",
            Order.Status.EXPIRED,
            day_start.replace(day=20, hour=23, minute=59),
        )

        category = Category.objects.create(
            name="Active category",
            slug="dashboard-active-category",
            is_active=True,
        )
        inactive_category = Category.objects.create(
            name="Inactive category",
            slug="dashboard-inactive-category",
            is_active=False,
        )
        MenuItem.objects.create(
            category=category,
            name="Available item",
            price=100,
            is_available=True,
        )
        MenuItem.objects.create(
            category=category,
            name="Unavailable item",
            price=100,
            is_available=False,
        )
        MenuItem.objects.create(
            category=inactive_category,
            name="Item in inactive category",
            price=100,
            is_available=True,
        )
        RestaurantTable.objects.create(table_number="DASH-2", is_active=False)

        summary = ManagementDashboardService.build_summary(now=now)

        self.assertEqual(str(summary.business_date), "2026-12-21")
        self.assertEqual(summary.today_order_count, 4)
        self.assertEqual(summary.pending_payment_count, 1)
        self.assertEqual(summary.queued_count, 1)
        self.assertEqual(summary.in_preparation_count, 1)
        self.assertEqual(summary.ready_count, 1)
        self.assertEqual(summary.completed_today_count, 1)
        self.assertEqual(summary.active_menu_item_count, 1)
        self.assertEqual(summary.active_table_count, 1)
        self.assertTrue(summary.orders_enabled)
        self.assertEqual(summary.opening_time, time(9, 0))
        self.assertEqual(summary.closing_time, time(23, 0))
        self.assertEqual(summary.timezone, "Asia/Tehran")
