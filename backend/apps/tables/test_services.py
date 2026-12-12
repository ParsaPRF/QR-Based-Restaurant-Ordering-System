from unittest.mock import patch

from django.core.exceptions import ValidationError
from django.test import TestCase


from redis.exceptions import RedisError

from apps.tables.models import RestaurantTable
from apps.tables.services.rate_limiter import (
    TableRateLimiterUnavailable,
)
from apps.tables.services.verification import (
    InvalidTableCredentials,
    TableAccessRateLimited,
    verify_manual_table_access,
)


class ManualTableVerificationTests(TestCase):
    def setUp(self):
        self.table = RestaurantTable.objects.create(
            table_number="10",
        )
        self.table.set_access_code("123456")

    @patch("apps.tables.services.rate_limiter.get_redis_client")
    def test_valid_credentials_resolve_table(self, redis_client):
        redis_client.return_value.eval.return_value = [1, 0]

        result = verify_manual_table_access(
            table_number="10",
            access_code="123456",
            client_ip="127.0.0.1",
        )

        self.assertEqual(result.pk, self.table.pk)
        redis_client.return_value.eval.assert_called_once()

    @patch("apps.tables.services.rate_limiter.get_redis_client")
    def test_invalid_code_records_failed_attempt(self, redis_client):
        redis_client.return_value.eval.side_effect = [
            [1, 0],
            1,
        ]

        with self.assertRaises(InvalidTableCredentials):
            verify_manual_table_access(
                table_number="10",
                access_code="654321",
                client_ip="127.0.0.1",
            )

        self.assertEqual(
            redis_client.return_value.eval.call_count,
            2,
        )

    @patch("apps.tables.services.rate_limiter.get_redis_client")
    def test_rate_limited_request_is_rejected(self, redis_client):
        redis_client.return_value.eval.return_value = [0, 30]

        with self.assertRaises(TableAccessRateLimited) as context:
            verify_manual_table_access(
                table_number="10",
                access_code="123456",
                client_ip="127.0.0.1",
            )

        self.assertEqual(context.exception.retry_after, 30)

    @patch("apps.tables.services.rate_limiter.get_redis_client")
    def test_redis_failure_fails_closed(self, redis_client):
        redis_client.return_value.eval.side_effect = (
            RedisError("Redis unavailable")
        )

        with self.assertRaises(TableRateLimiterUnavailable):
            verify_manual_table_access(
                table_number="10",
                access_code="123456",
                client_ip="127.0.0.1",
            )

    @patch("apps.tables.services.rate_limiter.get_redis_client")
    def test_unknown_table_records_failed_attempt(self, redis_client):
        redis_client.return_value.eval.side_effect = [
            [1, 0],
            1,
        ]

        with self.assertRaises(InvalidTableCredentials):
            verify_manual_table_access(
                table_number="999",
                access_code="123456",
                client_ip="127.0.0.1",
            )