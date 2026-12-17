from decimal import Decimal
from tempfile import TemporaryDirectory

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import override_settings
from django.urls import reverse
from django.utils import timezone
from rest_framework.test import APITestCase

from apps.catalog.models import Category, MenuItem
from apps.orders.models import Order, OrderActivity, OrderItem
from apps.payments.models import Payment
from apps.tables.models import RestaurantTable
from apps.tables.services.sessions import create_table_session

User = get_user_model()


class CustomerOrderAndStaffWorkflowAPITests(APITestCase):
    def setUp(self):
        self.customer = User.objects.create_user(
            phone_number='+989121234567',
        )
        self.other_customer = User.objects.create_user(
            phone_number='+989121234568',
        )

        self.kitchen_staff = User.objects.create_user(
            phone_number='+989121234569',
            staff_role='KITCHEN',
        )
        self.service_staff = User.objects.create_user(
            phone_number='+989121234570',
            staff_role='SERVICE',
        )
        self.manager = User.objects.create_user(
            phone_number='+989121234571',
            staff_role='MANAGER',
        )

        self.table = RestaurantTable.objects.create(table_number='17')
        self.session, _token = create_table_session(
            self.table,
            customer=self.customer,
        )

        self.category = Category.objects.create(
            name='Test',
            slug='test',
        )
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

    def mark_order_ready(self):
        self.item.status = OrderItem.Status.READY
        self.item.save(update_fields=['status'])

        self.order.status = Order.Status.READY
        self.order.ready_at = timezone.now()
        self.order.save(update_fields=['status', 'ready_at'])

    # Customer order access

    def test_customer_can_list_only_own_orders(self):
        self.client.force_authenticate(user=self.customer)

        response = self.client.get(
            reverse('orders:customer-order-list')
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(
            str(response.data[0]['id']),
            str(self.order.pk),
        )

        self.assertNotIn('customer_id', response.data[0])
        self.assertNotIn('image_url', response.data[0]['items'][0])

    def test_customer_cannot_read_another_customers_order(self):
        self.client.force_authenticate(user=self.other_customer)

        response = self.client.get(
            reverse(
                'orders:customer-order-detail',
                kwargs={'order_id': self.order.pk},
            )
        )

        self.assertEqual(response.status_code, 404)

    # Role-based access

    def test_customer_cannot_access_staff_endpoints(self):
        self.client.force_authenticate(user=self.customer)

        kitchen_response = self.client.get(
            reverse('orders:kitchen-orders')
        )
        service_response = self.client.get(
            reverse('orders:service-ready-orders')
        )

        self.assertEqual(kitchen_response.status_code, 403)
        self.assertEqual(service_response.status_code, 403)

    def test_kitchen_cannot_access_service_workflow(self):
        self.client.force_authenticate(user=self.kitchen_staff)
        self.mark_order_ready()

        response = self.client.get(
            reverse('orders:service-ready-orders')
        )

        self.assertEqual(response.status_code, 403)

        response = self.client.post(
            reverse(
                'orders:service-order-deliver',
                kwargs={'order_id': self.order.pk},
            ),
            {},
            format='json',
        )

        self.assertEqual(response.status_code, 403)

    def test_service_cannot_access_kitchen_workflow(self):
        self.client.force_authenticate(user=self.service_staff)

        response = self.client.get(
            reverse('orders:kitchen-orders')
        )

        self.assertEqual(response.status_code, 403)

        response = self.client.patch(
            reverse(
                'orders:kitchen-item-status',
                kwargs={'item_id': self.item.pk},
            ),
            {'status': OrderItem.Status.IN_PREPARATION},
            format='json',
        )

        self.assertEqual(response.status_code, 403)

    def test_manager_can_access_both_workflows(self):
        self.client.force_authenticate(user=self.manager)

        kitchen_response = self.client.get(
            reverse('orders:kitchen-orders')
        )
        service_response = self.client.get(
            reverse('orders:service-ready-orders')
        )

        self.assertEqual(kitchen_response.status_code, 200)
        self.assertEqual(service_response.status_code, 200)

    # Kitchen workflow

    def test_kitchen_queue_includes_customer_and_image_url(self):
        self.client.force_authenticate(user=self.kitchen_staff)

        with TemporaryDirectory() as media_root:
            with override_settings(MEDIA_ROOT=media_root):
                self.menu_item.image.save(
                    'test-food.png',
                    SimpleUploadedFile(
                        'test-food.png',
                        b'test-image-content',
                        content_type='image/png',
                    ),
                    save=True,
                )

                response = self.client.get(
                    reverse('orders:kitchen-orders')
                )

                self.assertEqual(response.status_code, 200)
                self.assertEqual(len(response.data), 1)

                order_data = response.data[0]

                self.assertEqual(
                    order_data['customer_id'],
                    self.customer.pk,
                )
                self.assertIn('ready_at', order_data)
                self.assertIn('delivered_at', order_data)

                item_data = order_data['items'][0]
                self.assertIn('image_url', item_data)
                self.assertTrue(
                    item_data['image_url'].endswith(
                        '/menu-items/test-food.png'
                    )
                )

    def test_kitchen_can_advance_item_and_order_status(self):
        self.client.force_authenticate(user=self.kitchen_staff)

        url = reverse(
            'orders:kitchen-item-status',
            kwargs={'item_id': self.item.pk},
        )

        response = self.client.patch(
            url,
            {'status': OrderItem.Status.IN_PREPARATION},
            format='json',
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.data['status'],
            Order.Status.IN_PREPARATION,
        )

        self.order.refresh_from_db()
        self.assertEqual(
            self.order.status,
            Order.Status.IN_PREPARATION,
        )

        response = self.client.patch(
            url,
            {'status': OrderItem.Status.READY},
            format='json',
        )

        self.assertEqual(response.status_code, 200)

        self.order.refresh_from_db()
        self.assertEqual(self.order.status, Order.Status.READY)
        self.assertIsNotNone(self.order.ready_at)

        self.assertEqual(
            OrderActivity.objects.filter(
                order=self.order,
                action='ITEM_STATUS_CHANGED',
            ).count(),
            2,
        )
        self.assertTrue(
            OrderActivity.objects.filter(
                order=self.order,
                action='ORDER_READY',
            ).exists()
        )

    # Service workflow

    def test_service_queue_returns_only_ready_orders(self):
        self.client.force_authenticate(user=self.service_staff)
        self.mark_order_ready()

        response = self.client.get(
            reverse('orders:service-ready-orders')
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(
            str(response.data[0]['id']),
            str(self.order.pk),
        )
        self.assertIsNotNone(response.data[0]['ready_at'])

    def test_service_cannot_deliver_order_before_ready(self):
        self.client.force_authenticate(user=self.service_staff)

        response = self.client.post(
            reverse(
                'orders:service-order-deliver',
                kwargs={'order_id': self.order.pk},
            ),
            {},
            format='json',
        )

        self.assertEqual(response.status_code, 409)

    def test_service_can_confirm_delivery_and_create_audit_log(self):
        self.client.force_authenticate(user=self.service_staff)
        self.mark_order_ready()

        response = self.client.post(
            reverse(
                'orders:service-order-deliver',
                kwargs={'order_id': self.order.pk},
            ),
            {},
            format='json',
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.data['status'],
            Order.Status.COMPLETED,
        )
        self.assertIsNotNone(response.data['delivered_at'])

        self.order.refresh_from_db()

        self.assertEqual(
            self.order.status,
            Order.Status.COMPLETED,
        )
        self.assertIsNotNone(self.order.delivered_at)
        self.assertEqual(
            self.order.delivered_by,
            self.service_staff,
        )

        self.assertTrue(
            OrderActivity.objects.filter(
                order=self.order,
                actor=self.service_staff,
                action='ORDER_DELIVERED',
            ).exists()
        )
    def test_kitchen_queue_includes_orders_delivered_today(self):
        self.mark_order_ready()

        self.client.force_authenticate(user=self.service_staff)

        delivery_response = self.client.post(
            reverse(
                'orders:service-order-deliver',
                kwargs={'order_id': self.order.pk},
            ),
            {},
            format='json',
        )

        self.assertEqual(delivery_response.status_code, 200)

        self.client.force_authenticate(user=self.kitchen_staff)

        response = self.client.get(reverse('orders:kitchen-orders'))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(
            response.data[0]['status'],
            Order.Status.COMPLETED,
        )
