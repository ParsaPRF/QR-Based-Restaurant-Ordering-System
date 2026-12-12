from datetime import timedelta

from django.core.exceptions import ValidationError
from django.db.models.deletion import ProtectedError
from django.test import TestCase
from django.utils import timezone

from apps.tables.models import RestaurantTable, TableSession
from apps.tables.services.sessions import (
    create_table_session,
    get_valid_table_session,
    revoke_table_session,
)
from apps.tables.services.verification import (
    InvalidTableCredentials,
    TableUnavailable,
    resolve_qr_table,
)


class RestaurantTableTests(TestCase):
    def setUp(self):
        self.table = RestaurantTable.objects.create(
            table_number="1",
        )
        self.table.set_access_code("123456")

    def test_access_code_is_hashed(self):
        self.assertNotEqual(
            self.table.access_code_hash,
            "123456",
        )
        self.assertTrue(
            self.table.check_access_code("123456")
        )

    def test_invalid_access_code_is_rejected(self):
        self.assertFalse(
            self.table.check_access_code("654321")
        )

    def test_access_code_requires_six_digits(self):
        with self.assertRaises(ValidationError):
            self.table.set_access_code("12345")

    def test_qr_token_is_stored_as_digest(self):
        token = self.table.rotate_qr_token()

        self.assertNotEqual(
            self.table.qr_token_digest,
            token,
        )
        self.assertTrue(
            self.table.matches_qr_token(token)
        )

    def test_rotating_qr_invalidates_previous_token(self):
        old_token = self.table.rotate_qr_token()
        new_token = self.table.rotate_qr_token()

        self.assertFalse(
            self.table.matches_qr_token(old_token)
        )
        self.assertTrue(
            self.table.matches_qr_token(new_token)
        )

    def test_deactivation_revokes_active_sessions(self):
        session, _ = create_table_session(self.table)

        self.table.deactivate()

        session.refresh_from_db()

        self.assertFalse(self.table.is_active)
        self.assertEqual(
            session.status,
            TableSession.Status.REVOKED,
        )

    def test_table_with_sessions_cannot_be_deleted(self):
        create_table_session(self.table)

        with self.assertRaises(ProtectedError):
            self.table.delete()


class TableSessionTests(TestCase):
    def setUp(self):
        self.table = RestaurantTable.objects.create(
            table_number="2",
        )

    def test_session_token_is_stored_as_digest(self):
        session, raw_token = create_table_session(self.table)

        self.assertNotEqual(
            session.token_digest,
            raw_token,
        )

        self.assertTrue(
            get_valid_table_session(raw_token)
        )

    def test_session_is_valid_before_expiration(self):
        session, raw_token = create_table_session(self.table)

        self.assertTrue(session.is_valid)
        self.assertIsNotNone(
            get_valid_table_session(raw_token)
        )

    def test_expired_session_is_marked_expired(self):
        session, raw_token = create_table_session(self.table)

        session.expires_at = (
            timezone.now() - timedelta(seconds=1)
        )
        session.save(update_fields=["expires_at"])

        self.assertIsNone(
            get_valid_table_session(raw_token)
        )

        session.refresh_from_db()

        self.assertEqual(
            session.status,
            TableSession.Status.EXPIRED,
        )

    def test_revoked_session_is_invalid(self):
        _, raw_token = create_table_session(self.table)

        self.assertTrue(
            revoke_table_session(raw_token)
        )

        self.assertIsNone(
            get_valid_table_session(raw_token)
        )

    def test_inactive_table_cannot_place_orders(self):
        session, _ = create_table_session(self.table)

        self.table.deactivate()

        session.refresh_from_db()

        self.assertFalse(session.can_place_orders)


class TableQRVerificationTests(TestCase):
    def setUp(self):
        self.table = RestaurantTable.objects.create(
            table_number="3",
        )

    def test_valid_qr_resolves_table(self):
        token = self.table.rotate_qr_token()

        resolved_table = resolve_qr_table(token)

        self.assertEqual(
            resolved_table.pk,
            self.table.pk,
        )

    def test_invalid_qr_is_rejected(self):
        with self.assertRaises(InvalidTableCredentials):
            resolve_qr_table("invalid-token")

    def test_inactive_table_qr_is_rejected(self):
        token = self.table.rotate_qr_token()
        self.table.deactivate()

        with self.assertRaises(TableUnavailable):
            resolve_qr_table(token)