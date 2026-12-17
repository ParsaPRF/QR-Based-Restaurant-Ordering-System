import json
from decimal import Decimal
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from django.urls import reverse
from rest_framework.test import APITestCase

from apps.orders.models import Order
from apps.payments.gateways.zarinpal import request_payment
from apps.payments.models import Payment, PaymentAttempt
from apps.tables.models import RestaurantTable
from apps.tables.services.sessions import create_table_session

User = get_user_model()


class _FakeResponse:
    def __init__(self, payload):
        self.payload = json.dumps(payload).encode('utf-8')

    def __enter__(self):
        return self

    def __exit__(self, *_args):
        return False

    def read(self):
        return self.payload


class ZarinpalGatewayTests(TestCase):
    @override_settings(
        ZARINPAL_MERCHANT_ID='12345678-1234-1234-1234-123456789012',
        ZARINPAL_API_BASE_URL='https://sandbox.zarinpal.com',
        ZARINPAL_TIMEOUT_SECONDS=5,
    )
    @patch('apps.payments.gateways.zarinpal.urlopen')
    def test_request_converts_toman_to_rial(self, mocked_urlopen):
        mocked_urlopen.return_value = _FakeResponse({
            'data': {'code': 100, 'authority': 'A000000000000000000000000000000000'},
            'errors': [],
        })

        result = request_payment(
            amount_toman=Decimal('125000'),
            description='Order test',
            callback_url='http://localhost:8000/api/v1/payments/zarinpal/callback/',
        )

        sent_request = mocked_urlopen.call_args.args[0]
        payload = json.loads(sent_request.data.decode('utf-8'))
        self.assertEqual(sent_request.full_url, 'https://sandbox.zarinpal.com/pg/v4/payment/request.json')
        self.assertEqual(payload['amount'], 1250000)
        self.assertEqual(result['amount_rial'], 1250000)


class ZarinpalPaymentAPITests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(phone_number='+989121234567')
        self.other_user = User.objects.create_user(phone_number='+989121234568')
        self.table = RestaurantTable.objects.create(table_number='12')
        self.table_session, self.table_token = create_table_session(
            self.table,
            customer=self.user,
        )
        self.order = Order.objects.create(
            customer=self.user,
            table=self.table,
            table_session=self.table_session,
            status=Order.Status.PENDING_PAYMENT,
            subtotal=Decimal('125000'),
            total=Decimal('125000'),
        )
        self.payment = Payment.objects.create(
            order=self.order,
            amount=Decimal('125000'),
            currency='TOMAN',
        )
        self.url = reverse('payments:request', kwargs={'payment_id': self.payment.pk})
        self.client.force_authenticate(user=self.user)

    @override_settings(ZARINPAL_MERCHANT_ID='12345678-1234-1234-1234-123456789012')
    @patch('apps.payments.views.request_payment')
    def test_request_creates_attempt_and_returns_sandbox_url(self, mocked_request):
        mocked_request.return_value = {
            'code': 100,
            'authority': 'A000000000000000000000000000000000',
            'message': 'Success',
            'amount_rial': 1250000,
        }
        response = self.client.post(self.url, {}, format='json')
        self.assertEqual(response.status_code, 201)
        self.assertIn('/pg/StartPay/A000000000000000000000000000000000', response.data['payment_url'])
        attempt = PaymentAttempt.objects.get(payment=self.payment)
        self.assertEqual(attempt.provider, 'zarinpal')
        self.assertEqual(attempt.provider_amount, Decimal('1250000'))
        self.assertEqual(attempt.provider_authority, 'A000000000000000000000000000000000')
        self.assertEqual(attempt.status, PaymentAttempt.Status.REDIRECTED)

    @override_settings(ZARINPAL_MERCHANT_ID='12345678-1234-1234-1234-123456789012')
    @patch('apps.payments.views.request_payment')
    def test_repeated_request_reuses_existing_authority(self, mocked_request):
        mocked_request.return_value = {
            'code': 100,
            'authority': 'A000000000000000000000000000000000',
            'message': 'Success',
            'amount_rial': 1250000,
        }
        first = self.client.post(self.url, {}, format='json')
        second = self.client.post(self.url, {}, format='json')
        self.assertEqual(first.status_code, 201)
        self.assertEqual(second.status_code, 200)
        self.assertEqual(PaymentAttempt.objects.filter(payment=self.payment).count(), 1)
        mocked_request.assert_called_once()

    @override_settings(ZARINPAL_MERCHANT_ID='')
    def test_customer_cannot_start_another_users_payment(self):
        self.client.force_authenticate(user=self.other_user)
        response = self.client.post(self.url, {}, format='json')
        self.assertEqual(response.status_code, 404)
        
    @patch('apps.payments.views.verify_payment')
    def test_callback_verifies_and_releases_order_to_kitchen(self, mocked_verify):
        attempt = PaymentAttempt.objects.create(
            payment=self.payment,
            attempt_number=1,
            idempotency_key='attempt-one',
            provider='zarinpal',
            provider_authority='A000000000000000000000000000000000',
            provider_amount=Decimal('1250000'),
            provider_amount_unit='RIAL',
            status=PaymentAttempt.Status.REDIRECTED,
        )
        mocked_verify.return_value = {
            'code': 100,
            'message': 'Paid',
            'ref_id': 123456789,
            'amount_rial': 1250000,
        }
        response = self.client.get(reverse('payments:zarinpal-callback'), {
            'Authority': attempt.provider_authority,
            'Status': 'OK',
        })
        self.assertEqual(response.status_code, 302)
        self.assertIn('status=success', response['Location'])
        self.payment.refresh_from_db()
        self.order.refresh_from_db()
        attempt.refresh_from_db()
        self.assertEqual(self.payment.status, Payment.Status.SUCCESS)
        self.assertEqual(self.order.status, Order.Status.QUEUED)
        self.assertEqual(attempt.status, PaymentAttempt.Status.SUCCESS)
        self.assertEqual(attempt.provider_reference, '123456789')

    def test_cancelled_callback_does_not_mark_payment_successful(self):
        attempt = PaymentAttempt.objects.create(
            payment=self.payment,
            attempt_number=1,
            idempotency_key='attempt-cancelled',
            provider='zarinpal',
            provider_authority='A000000000000000000000000000000001',
            provider_amount=Decimal('1250000'),
            provider_amount_unit='RIAL',
            status=PaymentAttempt.Status.REDIRECTED,
        )
        response = self.client.get(reverse('payments:zarinpal-callback'), {
            'Authority': attempt.provider_authority,
            'Status': 'NOK',
        })
        self.assertEqual(response.status_code, 302)
        self.payment.refresh_from_db()
        self.order.refresh_from_db()
        self.assertEqual(self.payment.status, Payment.Status.FAILED)
        self.assertEqual(self.order.status, Order.Status.PENDING_PAYMENT)
