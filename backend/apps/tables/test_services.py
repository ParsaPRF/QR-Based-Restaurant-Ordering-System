from unittest.mock import patch

from django.test import TestCase, override_settings

from redis.exceptions import RedisError

from apps.tables.models import RestaurantTable
from apps.tables.services.rate_limiter import (
    RateLimitDecision,
    TableRateLimiterUnavailable,
    consume_access_attempt,
)
from apps.tables.services.verification import (
    InvalidTableCredentials,
    TableAccessRateLimited,
    TableUnavailable,
    verify_manual_table_access,
)


@override_settings(
    OTP_IDENTIFIER_SECRET="test-identifier-secret",
    TABLE_ACCESS_MAX_ATTEMPTS=5,
    TABLE_ACCESS_TABLE_RATE_LIMIT=50,
    TABLE_ACCESS_IP_RATE_LIMIT=50,
    TABLE_ACCESS_RATE_LIMIT_WINDOW_SECONDS=900,
)
class TableAccessRateLimiterTests(TestCase):
    @patch("apps.tables.services.rate_limiter.get_redis_client")
    def test_allowed_attempt_atomically_consumes_all_three_limits(
        self,
        redis_client,
    ):
        redis_client.return_value.eval.return_value = [1, 0]

        decision = consume_access_attempt(
            table_number="10",
            client_ip="127.0.0.1",
        )

        self.assertEqual(decision, RateLimitDecision(True, 0))
        redis_client.return_value.eval.assert_called_once()

        eval_args = redis_client.return_value.eval.call_args.args
        self.assertEqual(eval_args[1], 3)
        self.assertEqual(eval_args[-4:], (5, 50, 50, 900))
        self.assertEqual(len(eval_args[2:5]), 3)

    @patch("apps.tables.services.rate_limiter.get_redis_client")
    def test_blocked_attempt_returns_retry_after(self, redis_client):
        redis_client.return_value.eval.return_value = [0, 30]

        decision = consume_access_attempt(
            table_number="10",
            client_ip="127.0.0.1",
        )

        self.assertEqual(decision, RateLimitDecision(False, 30))
        redis_client.return_value.eval.assert_called_once()

    @patch("apps.tables.services.rate_limiter.get_redis_client")
    def test_redis_failure_fails_closed(self, redis_client):
        redis_client.return_value.eval.side_effect = RedisError(
            "Redis unavailable"
        )

        with self.assertRaises(TableRateLimiterUnavailable):
            consume_access_attempt(
                table_number="10",
                client_ip="127.0.0.1",
            )

        redis_client.return_value.eval.assert_called_once()

    @patch("apps.tables.services.rate_limiter.get_redis_client")
    def test_invalid_ip_is_rejected_before_redis_access(self, redis_client):
        with self.assertRaises(ValueError):
            consume_access_attempt(
                table_number="10",
                client_ip="not-an-ip",
            )

        redis_client.assert_not_called()


class ManualTableVerificationTests(TestCase):
    def setUp(self):
        self.table = RestaurantTable.objects.create(
            table_number="10",
        )
        self.table.set_access_code("123456")

    @patch("apps.tables.services.rate_limiter.get_redis_client")
    def test_valid_credentials_resolve_table_and_consume_one_attempt(
        self,
        redis_client,
    ):
        redis_client.return_value.eval.return_value = [1, 0]

        result = verify_manual_table_access(
            table_number="10",
            access_code="123456",
            client_ip="127.0.0.1",
        )

        self.assertEqual(result.pk, self.table.pk)
        redis_client.return_value.eval.assert_called_once()

    @patch("apps.tables.services.rate_limiter.get_redis_client")
    def test_invalid_code_consumes_one_attempt(self, redis_client):
        redis_client.return_value.eval.return_value = [1, 0]

        with self.assertRaises(InvalidTableCredentials):
            verify_manual_table_access(
                table_number="10",
                access_code="654321",
                client_ip="127.0.0.1",
            )

        redis_client.return_value.eval.assert_called_once()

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
        redis_client.return_value.eval.assert_called_once()

    @patch("apps.tables.services.rate_limiter.get_redis_client")
    def test_redis_failure_fails_closed(self, redis_client):
        redis_client.return_value.eval.side_effect = RedisError(
            "Redis unavailable"
        )

        with self.assertRaises(TableRateLimiterUnavailable):
            verify_manual_table_access(
                table_number="10",
                access_code="123456",
                client_ip="127.0.0.1",
            )

        redis_client.return_value.eval.assert_called_once()

    @patch("apps.tables.services.rate_limiter.get_redis_client")
    def test_unknown_table_consumes_one_attempt(self, redis_client):
        redis_client.return_value.eval.return_value = [1, 0]

        with self.assertRaises(InvalidTableCredentials):
            verify_manual_table_access(
                table_number="999",
                access_code="123456",
                client_ip="127.0.0.1",
            )

        redis_client.return_value.eval.assert_called_once()

    @patch("apps.tables.services.rate_limiter.get_redis_client")
    def test_inactive_table_consumes_one_attempt(self, redis_client):
        redis_client.return_value.eval.return_value = [1, 0]
        self.table.deactivate()

        with self.assertRaises(TableUnavailable):
            verify_manual_table_access(
                table_number="10",
                access_code="123456",
                client_ip="127.0.0.1",
            )

        redis_client.return_value.eval.assert_called_once()
