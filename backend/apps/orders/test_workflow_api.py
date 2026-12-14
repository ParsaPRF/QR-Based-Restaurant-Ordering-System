from decimal import Decimal

from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework.test import APITestCase

from apps.catalog.models import Category, MenuItem
from apps.orders.models import Order, OrderItem
from apps.payments.models import Payment
from apps.tables.models import RestaurantTable
from apps.tables.services.sessions import create_table_session

User = get_user_model()


class CustomerOrderAndKitchenAPITests(APITestCase):
    def setUp(self):
        self.customer = User.objects.create_user(phone_number='+989121234567')
        self.other_customer = User.objects.create_user(phone_number='+989121234568')
        self.staff = User.objects.create_user(
            phone_number='+989121234569',
            is_staff=True,
        )
        self.table = RestaurantTable.objects.create(table_number='17')
        self.session, _token = create_table_session(self.table, customer=self.customer)
        self.category = Category.objects.create(name='Test', slug='test')
        self.menu_item = MenuItem.objects.create(
            category=self.category,
            name='Test food',
            price=Decimal('100000'),
        )
        self.order = Order.objects.create(
            customer=self.customer,
            table=self.table,
            table_session=self.session,
            status=Order.Status.QUEUED,
            subtotal=Decimal('100000'),
            total=Decimal('100000'),
        )
        self.payment = Payment.objects.create(
            order=self.order,
            amount=Decimal('100000'),
            status=Payment.Status.SUCCESS,
        )
        self.item = OrderItem.objects.create(
            order=self.order,
            menu_item=self.menu_item,
            food_name_snapshot='Test food',
            unit_price_snapshot=Decimal('100000'),
            quantity=1,
            line_total=Decimal('100000'),
        )

    def test_customer_can_list_only_own_orders(self):
        self.client.force_authenticate(user=self.customer)
        response = self.client.get(reverse('orders:customer-order-list'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(str(response.data[0]['id']), str(self.order.pk))

    def test_customer_cannot_read_another_customers_order(self):
        self.client.force_authenticate(user=self.other_customer)
        response = self.client.get(
            reverse('orders:customer-order-detail', kwargs={'order_id': self.order.pk})
        )
        self.assertEqual(response.status_code, 404)

    def test_customer_cannot_access_kitchen_queue(self):
        self.client.force_authenticate(user=self.customer)
        response = self.client.get(reverse('orders:kitchen-orders'))
        self.assertEqual(response.status_code, 403)

    def test_staff_can_advance_item_and_order_status(self):
        self.client.force_authenticate(user=self.staff)
        url = reverse('orders:kitchen-item-status', kwargs={'item_id': self.item.pk})

        response = self.client.patch(url, {'status': OrderItem.Status.IN_PREPARATION}, format='json')
        self.assertEqual(response.status_code, 200)
        self.order.refresh_from_db()
        self.assertEqual(self.order.status, Order.Status.IN_PREPARATION)

        response = self.client.patch(url, {'status': OrderItem.Status.READY}, format='json')
        self.assertEqual(response.status_code, 200)
        self.order.refresh_from_db()
        self.assertEqual(self.order.status, Order.Status.READY)

    def test_order_cannot_be_completed_until_all_items_are_ready(self):
        self.client.force_authenticate(user=self.staff)
        url = reverse('orders:kitchen-order-complete', kwargs={'order_id': self.order.pk})
        response = self.client.post(url, {}, format='json')
        self.assertEqual(response.status_code, 409)
