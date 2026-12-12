from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.urls import reverse

from rest_framework import status
from rest_framework.test import APITestCase

from apps.tables.models import (
    RestaurantTable,
    TableSession,
    digest_token,
)
from apps.tables.services.rate_limiter import TableRateLimiterUnavailable
from apps.tables.services.verification import (
    InvalidTableCredentials,
    TableAccessRateLimited,
)


class TableAccessAPITests(APITestCase):
    def setUp(self):
        self.table = RestaurantTable.objects.create(
            table_number="10",
        )
        self.table.set_access_code("123456")
        self.qr_token = self.table.rotate_qr_token()

    def test_valid_qr_creates_session(self):
        response = self.client.post(
            reverse("tables:qr-resolve"),
            {"token": self.qr_token},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        raw_token = response.data["table_session_token"]
        session = TableSession.objects.get(table=self.table)

        self.assertEqual(
            session.token_digest,
            digest_token(raw_token),
        )

    def test_invalid_qr_returns_404(self):
        response = self.client.post(
            reverse("tables:qr-resolve"),
            {"token": "x" * 43},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_inactive_table_qr_returns_409(self):
        self.table.deactivate()

        response = self.client.post(
            reverse("tables:qr-resolve"),
            {"token": self.qr_token},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_409_CONFLICT)

    @patch("apps.tables.views.verify_manual_table_access")
    def test_valid_manual_access_creates_session(self, verify_access):
        verify_access.return_value = self.table

        response = self.client.post(
            reverse("tables:manual-verify"),
            {
                "table_number": "10",
                "access_code": "123456",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        verify_access.assert_called_once()

        self.assertEqual(
            TableSession.objects.filter(table=self.table).count(),
            1,
        )

    @patch("apps.tables.views.verify_manual_table_access")
    def test_invalid_manual_credentials_return_400(self, verify_access):
        verify_access.side_effect = InvalidTableCredentials

        response = self.client.post(
            reverse("tables:manual-verify"),
            {
                "table_number": "10",
                "access_code": "654321",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    @patch("apps.tables.views.verify_manual_table_access")
    def test_rate_limited_manual_access_returns_429(self, verify_access):
        verify_access.side_effect = TableAccessRateLimited(30)

        response = self.client.post(
            reverse("tables:manual-verify"),
            {
                "table_number": "10",
                "access_code": "123456",
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_429_TOO_MANY_REQUESTS,
        )
        self.assertEqual(response["Retry-After"], "30")

    @patch("apps.tables.views.verify_manual_table_access")
    def test_redis_failure_returns_503(self, verify_access):
        verify_access.side_effect = TableRateLimiterUnavailable

        response = self.client.post(
            reverse("tables:manual-verify"),
            {
                "table_number": "10",
                "access_code": "123456",
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_503_SERVICE_UNAVAILABLE,
        )

    def test_current_session_requires_token(self):
        response = self.client.get(
            reverse("tables:current-session")
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED,
        )

    def test_current_session_returns_valid_session(self):
        session, raw_token = self._create_session()

        response = self.client.get(
            reverse("tables:current-session"),
            HTTP_X_TABLE_SESSION=raw_token,
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(str(response.data["id"]), str(session.pk))

    def test_current_session_can_be_revoked(self):
        session, raw_token = self._create_session()

        response = self.client.delete(
            reverse("tables:current-session"),
            HTTP_X_TABLE_SESSION=raw_token,
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_204_NO_CONTENT,
        )

        session.refresh_from_db()

        self.assertEqual(
            session.status,
            TableSession.Status.REVOKED,
        )

    def test_customer_can_be_attached_to_session(self):
        session, raw_token = self._create_session()

        user_model = get_user_model()
        customer = user_model.objects.create_user(
            phone_number="+989121234567",
        )

        self.client.force_authenticate(user=customer)

        response = self.client.post(
            reverse("tables:attach-customer"),
            {},
            format="json",
            HTTP_X_TABLE_SESSION=raw_token,
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        session.refresh_from_db()

        self.assertEqual(session.customer_id, customer.pk)

    def test_attaching_session_requires_authentication(self):
        _, raw_token = self._create_session()

        response = self.client.post(
            reverse("tables:attach-customer"),
            {},
            format="json",
            HTTP_X_TABLE_SESSION=raw_token,
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED,
        )

    def test_session_cannot_be_attached_to_another_customer(self):
        session, raw_token = self._create_session()

        user_model = get_user_model()

        first_customer = user_model.objects.create_user(
            phone_number="+989121234567",
        )
        second_customer = user_model.objects.create_user(
            phone_number="+989121234568",
        )

        self.client.force_authenticate(user=first_customer)

        first_response = self.client.post(
            reverse("tables:attach-customer"),
            {},
            format="json",
            HTTP_X_TABLE_SESSION=raw_token,
        )

        self.assertEqual(first_response.status_code, status.HTTP_200_OK)

        self.client.force_authenticate(user=second_customer)

        second_response = self.client.post(
            reverse("tables:attach-customer"),
            {},
            format="json",
            HTTP_X_TABLE_SESSION=raw_token,
        )

        self.assertEqual(
            second_response.status_code,
            status.HTTP_401_UNAUTHORIZED,
        )

        session.refresh_from_db()
        self.assertEqual(session.customer_id, first_customer.pk)

    def _create_session(self):
        from apps.tables.services.sessions import create_table_session

        return create_table_session(self.table)