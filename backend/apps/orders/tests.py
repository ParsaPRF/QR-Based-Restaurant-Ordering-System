from decimal import Decimal
from datetime import time, timedelta

from django.contrib.auth import get_user_model
from django.urls import reverse
from django.utils import timezone

from rest_framework import status
from rest_framework.test import APITestCase

from apps.catalog.models import Addon, Category, MenuItem, MenuItemAddon
from apps.orders.models import Order, OrderItem, OrderItemAddon
from apps.payments.models import Payment
from apps.restaurant_settings.models import RestaurantSettings
from apps.tables.models import RestaurantTable
from apps.tables.services.sessions import create_table_session


User = get_user_model()


class CheckoutAPITests(APITestCase):
    def setUp(self):
        restaurant_settings = RestaurantSettings.get_solo()
        restaurant_settings.orders_enabled = True
        restaurant_settings.opening_time = time.min
        restaurant_settings.closing_time = time.max
        restaurant_settings.timezone = "UTC"
        restaurant_settings.save()

        self.user = User.objects.create_user(
            phone_number="+989121234567",
        )
        self.other_user = User.objects.create_user(
            phone_number="+989121234568",
        )

        self.table = RestaurantTable.objects.create(
            table_number="12",
        )
        self.table_session, self.table_token = create_table_session(
            self.table,
            customer=self.user,
        )

        self.category = Category.objects.create(
            name="برگر",
            slug="burger",
        )
        self.addon = Addon.objects.create(name="پنیر")
        self.menu_item = MenuItem.objects.create(
            category=self.category,
            name="برگر مخصوص",
            price=Decimal("150000"),
        )
        self.menu_item_addon = MenuItemAddon.objects.create(
            menu_item=self.menu_item,
            addon=self.addon,
            price=Decimal("20000"),
        )

        self.client.force_authenticate(user=self.user)
        self.url = reverse("orders:checkout")
        self.headers = {
            "HTTP_X_TABLE_SESSION": self.table_token,
            "HTTP_IDEMPOTENCY_KEY": "checkout-test-key",
        }

    def payload(self):
        return {
            "items": [
                {
                    "menu_item_id": self.menu_item.pk,
                    "quantity": 2,
                    "addons": [
                        {
                            "addon_id": self.addon.pk,
                            "quantity": 1,
                        }
                    ],
                }
            ],
            "customer_note": "لطفاً سس جدا باشد.",
        }

    def test_checkout_is_rejected_when_order_intake_is_disabled(self):
        restaurant_settings = RestaurantSettings.get_solo()
        restaurant_settings.orders_enabled = False
        restaurant_settings.save()

        response = self.client.post(
            self.url,
            self.payload(),
            format="json",
            **self.headers,
        )

        self.assertEqual(response.status_code, status.HTTP_409_CONFLICT)
        self.assertEqual(response.data["code"], "ordering_closed")
        self.assertEqual(Order.objects.count(), 0)
        self.assertEqual(Payment.objects.count(), 0)

    def test_same_checkout_can_be_replayed_after_order_intake_is_disabled(self):
        first_response = self.client.post(
            self.url,
            self.payload(),
            format="json",
            **self.headers,
        )
        self.assertEqual(first_response.status_code, status.HTTP_201_CREATED)

        restaurant_settings = RestaurantSettings.get_solo()
        restaurant_settings.orders_enabled = False
        restaurant_settings.save()

        replay_response = self.client.post(
            self.url,
            self.payload(),
            format="json",
            **self.headers,
        )

        self.assertEqual(replay_response.status_code, status.HTTP_200_OK)
        self.assertEqual(
            replay_response.data["order"]["id"],
            first_response.data["order"]["id"],
        )
        self.assertEqual(Order.objects.count(), 1)
        self.assertEqual(Payment.objects.count(), 1)

    def test_checkout_creates_order_items_and_pending_payment(self):
        response = self.client.post(
            self.url,
            self.payload(),
            format="json",
            **self.headers,
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["order"]["status"], "PENDING_PAYMENT")
        self.assertEqual(response.data["order"]["subtotal"], "340000")
        self.assertEqual(response.data["order"]["total"], "340000")
        self.assertEqual(response.data["payment"]["status"], "PENDING")
        self.assertEqual(response.data["payment"]["amount"], "340000")

        order = Order.objects.get()
        payment = Payment.objects.get(order=order)
        order_item = OrderItem.objects.get(order=order)
        order_addon = OrderItemAddon.objects.get(order_item=order_item)

        self.assertEqual(order.customer, self.user)
        self.assertEqual(order.table, self.table)
        self.assertEqual(order.table_session, self.table_session)
        self.assertEqual(payment.amount, order.total)
        self.assertEqual(order_item.line_total, Decimal("300000"))
        self.assertEqual(order_addon.quantity, 2)
        self.assertEqual(order_addon.line_total, Decimal("40000"))

    def test_client_submitted_prices_are_ignored(self):
        payload = self.payload()
        payload["total"] = "1"
        payload["items"][0]["unit_price"] = "1"

        response = self.client.post(
            self.url,
            payload,
            format="json",
            **self.headers,
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["order"]["total"], "340000")

    def test_checkout_requires_table_session_header(self):
        response = self.client.post(
            self.url,
            self.payload(),
            format="json",
            HTTP_IDEMPOTENCY_KEY="checkout-test-key",
        )

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertEqual(Order.objects.count(), 0)

    def test_table_session_must_be_attached_to_current_customer(self):
        _, other_token = create_table_session(
            self.table,
            customer=self.other_user,
        )

        response = self.client.post(
            self.url,
            self.payload(),
            format="json",
            HTTP_X_TABLE_SESSION=other_token,
            HTTP_IDEMPOTENCY_KEY="checkout-test-key",
        )

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(Order.objects.count(), 0)

    def test_unattached_table_session_cannot_be_used_for_checkout(self):
        _, anonymous_token = create_table_session(self.table)

        response = self.client.post(
            self.url,
            self.payload(),
            format="json",
            HTTP_X_TABLE_SESSION=anonymous_token,
            HTTP_IDEMPOTENCY_KEY="checkout-test-key",
        )

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(Order.objects.count(), 0)

    def test_unavailable_menu_item_is_rejected(self):
        self.menu_item.is_available = False
        self.menu_item.save(update_fields=["is_available"])

        response = self.client.post(
            self.url,
            self.payload(),
            format="json",
            **self.headers,
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(Order.objects.count(), 0)
        self.assertEqual(Payment.objects.count(), 0)

    def test_inactive_category_item_is_rejected(self):
        self.category.is_active = False
        self.category.save(update_fields=["is_active"])

        response = self.client.post(
            self.url,
            self.payload(),
            format="json",
            **self.headers,
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(Order.objects.count(), 0)

    def test_addon_not_available_for_menu_item_is_rejected(self):
        another_addon = Addon.objects.create(name="قارچ")

        payload = self.payload()
        payload["items"][0]["addons"][0]["addon_id"] = another_addon.pk

        response = self.client.post(
            self.url,
            payload,
            format="json",
            **self.headers,
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(Order.objects.count(), 0)
        self.assertEqual(Payment.objects.count(), 0)

    def test_duplicate_addon_ids_are_rejected(self):
        payload = self.payload()
        payload["items"][0]["addons"].append({
            "addon_id": self.addon.pk,
            "quantity": 1,
        })

        response = self.client.post(
            self.url,
            payload,
            format="json",
            **self.headers,
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(Order.objects.count(), 0)

    def test_empty_cart_is_rejected(self):
        response = self.client.post(
            self.url,
            {"items": []},
            format="json",
            **self.headers,
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(Order.objects.count(), 0)

    def test_catalog_changes_do_not_change_order_snapshots(self):
        response = self.client.post(
            self.url,
            self.payload(),
            format="json",
            **self.headers,
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        self.menu_item.name = "برگر جدید"
        self.menu_item.price = Decimal("190000")
        self.menu_item.save(update_fields=["name", "price"])

        self.addon.name = "پنیر جدید"
        self.addon.save(update_fields=["name"])

        self.menu_item_addon.price = Decimal("30000")
        self.menu_item_addon.save(update_fields=["price"])

        order_item = OrderItem.objects.get()
        order_addon = OrderItemAddon.objects.get()

        self.assertEqual(order_item.food_name_snapshot, "برگر مخصوص")
        self.assertEqual(order_item.unit_price_snapshot, Decimal("150000"))
        self.assertEqual(order_addon.addon_name_snapshot, "پنیر")
        self.assertEqual(order_addon.unit_price_snapshot, Decimal("20000"))
        self.assertEqual(Order.objects.get().total, Decimal("340000"))

    def test_same_menu_item_with_different_configurations_stays_separate(self):
        second_addon = Addon.objects.create(name="قارچ")
        MenuItemAddon.objects.create(
            menu_item=self.menu_item,
            addon=second_addon,
            price=Decimal("25000"),
        )

        response = self.client.post(
            self.url,
            {
                "items": [
                    {
                        "menu_item_id": self.menu_item.pk,
                        "quantity": 1,
                        "addons": [
                            {"addon_id": self.addon.pk, "quantity": 1},
                        ],
                    },
                    {
                        "menu_item_id": self.menu_item.pk,
                        "quantity": 1,
                        "addons": [
                            {"addon_id": second_addon.pk, "quantity": 1},
                        ],
                    },
                ],
            },
            format="json",
            **self.headers,
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(OrderItem.objects.count(), 2)
        self.assertEqual(OrderItemAddon.objects.count(), 2)
        self.assertEqual(response.data["order"]["total"], "345000")

    def test_expired_table_session_is_rejected(self):
        self.table_session.expires_at = timezone.now() - timedelta(seconds=1)
        self.table_session.save(update_fields=["expires_at"])

        response = self.client.post(
            self.url,
            self.payload(),
            format="json",
            **self.headers,
        )

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertEqual(Order.objects.count(), 0)

    def test_checkout_replays_same_order_for_same_idempotency_key(self):
        first_response = self.client.post(
            self.url,
            self.payload(),
            format="json",
            **self.headers,
        )
        replay_response = self.client.post(
            self.url,
            self.payload(),
            format="json",
            **self.headers,
        )

        self.assertEqual(first_response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(replay_response.status_code, status.HTTP_200_OK)
        self.assertEqual(
            Order.objects.get().idempotency_key,
            "checkout-test-key",
        )
        self.assertEqual(Order.objects.count(), 1)
        self.assertEqual(Payment.objects.count(), 1)

    def test_reusing_idempotency_key_with_different_payload_returns_conflict(self):
        first_response = self.client.post(
            self.url,
            self.payload(),
            format="json",
            **self.headers,
        )
        changed_payload = self.payload()
        changed_payload["items"][0]["quantity"] = 3

        conflict_response = self.client.post(
            self.url,
            changed_payload,
            format="json",
            **self.headers,
        )

        self.assertEqual(first_response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(conflict_response.status_code, status.HTTP_409_CONFLICT)
        self.assertEqual(Order.objects.count(), 1)
        self.assertEqual(Payment.objects.count(), 1)

    def test_different_idempotency_keys_create_separate_orders(self):
        first_response = self.client.post(
            self.url,
            self.payload(),
            format="json",
            **self.headers,
        )
        second_headers = {
            **self.headers,
            "HTTP_IDEMPOTENCY_KEY": "another-checkout-key",
        }
        second_response = self.client.post(
            self.url,
            self.payload(),
            format="json",
            **second_headers,
        )

        self.assertEqual(first_response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(second_response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Order.objects.count(), 2)
        self.assertEqual(Payment.objects.count(), 2)

    def test_same_checkout_can_be_replayed_after_table_session_expires(self):
        first_response = self.client.post(
            self.url,
            self.payload(),
            format="json",
            **self.headers,
        )
        self.table_session.expires_at = timezone.now() - timedelta(seconds=1)
        self.table_session.save(update_fields=["expires_at"])

        replay_response = self.client.post(
            self.url,
            self.payload(),
            format="json",
            **self.headers,
        )

        self.assertEqual(first_response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(replay_response.status_code, status.HTTP_200_OK)
        self.assertEqual(Order.objects.count(), 1)
        self.assertEqual(Payment.objects.count(), 1)

    def test_checkout_requires_idempotency_key(self):
        response = self.client.post(
            self.url,
            self.payload(),
            format="json",
            HTTP_X_TABLE_SESSION=self.table_token,
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(Order.objects.count(), 0)
        self.assertEqual(Payment.objects.count(), 0)
