from datetime import timedelta
from urllib.parse import urlparse

from django.contrib.auth import get_user_model
from django.urls import reverse
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase

from apps.tables.models import RestaurantTable, TableSession
from apps.tables.services.sessions import create_table_session
from apps.tables.services.verification import (
    InvalidTableCredentials,
    resolve_qr_table,
)


User = get_user_model()


class ManagementTablesAPITests(APITestCase):
    def setUp(self):
        self.manager = User.objects.create_user(
            phone_number="+989120000101",
            staff_role=User.StaffRole.MANAGER,
        )
        self.client.force_authenticate(user=self.manager)
        self.list_url = reverse("management:tables-list")

    def create_table(self, number="10", code="123456"):
        table = RestaurantTable.objects.create(table_number=number)
        table.set_access_code(code)
        table.rotate_qr_token()
        return table

    def detail_url(self, table):
        return reverse("management:tables-detail", kwargs={"table_id": table.pk})

    def test_manager_can_list_tables_without_exposing_secrets(self):
        table = self.create_table()
        response = self.client.get(self.list_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 1)
        row = response.data["results"][0]
        self.assertEqual(row["id"], str(table.pk))
        self.assertIs(row["has_qr_code"], True)
        self.assertEqual(row["qr_status"], "active")
        self.assertIsNotNone(row["qr_token_expires_at"])
        self.assertIs(row["has_access_code"], True)
        self.assertEqual(row["active_sessions_count"], 0)
        self.assertNotIn("qr_token", row)
        self.assertNotIn("access_code", row)
        self.assertNotIn("qr_token_digest", row)
        self.assertNotIn("access_code_hash", row)

    def test_list_supports_search_active_filter_and_pagination(self):
        first = self.create_table("11")
        self.create_table("12")
        inactive = self.create_table("13")
        inactive.deactivate()

        response = self.client.get(
            self.list_url,
            {"search": "1", "is_active": "true", "page_size": 1},
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 2)
        self.assertEqual(len(response.data["results"]), 1)
        self.assertEqual(response.data["results"][0]["id"], str(first.pk))
        self.assertNotEqual(response.data["results"][0]["id"], str(inactive.pk))

    def test_invalid_active_filter_is_rejected(self):
        response = self.client.get(self.list_url, {"is_active": "maybe"})
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_create_returns_qr_and_access_code_once(self):
        response = self.client.post(
            self.list_url,
            {"table_number": "21", "access_code": "246810"},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        table = RestaurantTable.objects.get(table_number="21")
        self.assertEqual(response.data["access_code"], "246810")
        self.assertTrue(
            response.data["qr_code_data_url"].startswith("data:image/png;base64,")
        )
        qr_url = response.data["qr_url"]
        self.assertTrue(qr_url.startswith("http"))
        raw_token = urlparse(qr_url).path.rsplit("/", 1)[-1]
        self.assertTrue(table.matches_qr_token(raw_token))
        self.assertIsNotNone(table.qr_token_expires_at)
        self.assertGreater(table.qr_token_expires_at, timezone.now())
        self.assertTrue(table.check_access_code("246810"))
        self.assertNotEqual(table.qr_token_digest, raw_token)

    def test_persian_table_number_is_normalized_to_ascii(self):
        response = self.client.post(
            self.list_url,
            {"table_number": "۲۱", "access_code": "246810"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(RestaurantTable.objects.filter(table_number="21").exists())

    def test_table_number_must_contain_one_to_three_digits(self):
        for number in ("", "1000", "A1", "1 2"):
            with self.subTest(number=number):
                response = self.client.post(
                    self.list_url,
                    {"table_number": number, "access_code": "123456"},
                    format="json",
                )
                self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_duplicate_table_number_returns_conflict(self):
        self.create_table("22")
        response = self.client.post(
            self.list_url,
            {"table_number": "22", "access_code": "123456"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_409_CONFLICT)

    def test_invalid_access_code_is_rejected(self):
        response = self.client.post(
            self.list_url,
            {"table_number": "23", "access_code": "12345"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertFalse(RestaurantTable.objects.filter(table_number="23").exists())

    def test_unknown_create_field_is_rejected(self):
        response = self.client.post(
            self.list_url,
            {
                "table_number": "24",
                "access_code": "123456",
                "is_active": False,
            },
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_manager_can_update_table_number(self):
        table = self.create_table("25")
        response = self.client.patch(
            self.detail_url(table),
            {"table_number": "26"},
            format="json",
        )
        table.refresh_from_db()
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(table.table_number, "26")

    def test_duplicate_number_cannot_be_assigned(self):
        table = self.create_table("27")
        self.create_table("28")
        response = self.client.patch(
            self.detail_url(table),
            {"table_number": "28"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_409_CONFLICT)

    def test_detail_never_exposes_secrets(self):
        table = self.create_table("29")
        response = self.client.get(self.detail_url(table))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertNotIn("qr_url", response.data)
        self.assertNotIn("qr_code_data_url", response.data)
        self.assertNotIn("access_code", response.data)
        self.assertNotIn("qr_token_digest", response.data)
        self.assertNotIn("access_code_hash", response.data)

    def test_access_code_reset_returns_new_code_once(self):
        table = self.create_table("30")
        response = self.client.post(
            reverse(
                "management:tables-access-code",
                kwargs={"table_id": table.pk},
            ),
            {"access_code": "654321"},
            format="json",
        )
        table.refresh_from_db()
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["access_code"], "654321")
        self.assertTrue(table.check_access_code("654321"))
        self.assertFalse(table.check_access_code("123456"))
        self.assertNotIn("access_code", self.client.get(self.detail_url(table)).data)

    def test_qr_rotation_invalidates_previous_token(self):
        table = self.create_table("31")
        old_digest = table.qr_token_digest
        response = self.client.post(
            reverse(
                "management:tables-qr-rotate",
                kwargs={"table_id": table.pk},
            ),
            {},
            format="json",
        )
        table.refresh_from_db()
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertNotEqual(table.qr_token_digest, old_digest)
        self.assertTrue(response.data["qr_url"])
        self.assertTrue(
            response.data["qr_code_data_url"].startswith("data:image/png;base64,")
        )
        new_token = urlparse(response.data["qr_url"]).path.rsplit("/", 1)[-1]
        self.assertTrue(table.matches_qr_token(new_token))

    def test_expired_qr_token_is_rejected_by_server(self):
        table = self.create_table("35")
        raw_token = table.rotate_qr_token()
        table.qr_token_expires_at = timezone.now() - timedelta(seconds=1)
        table.save(update_fields=["qr_token_expires_at", "updated_at"])

        self.assertFalse(table.matches_qr_token(raw_token))
        with self.assertRaises(InvalidTableCredentials):
            resolve_qr_table(raw_token)

        response = self.client.get(self.detail_url(table))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["qr_status"], "expired")
        self.assertFalse(response.data["has_qr_code"])

    def test_manager_can_revoke_single_table_qr_without_revoking_sessions(self):
        table = self.create_table("36")
        raw_token = table.rotate_qr_token()
        session, _session_token = create_table_session(table)

        response = self.client.post(
            reverse(
                "management:tables-qr-revoke",
                kwargs={"table_id": table.pk},
            ),
            {},
            format="json",
        )

        table.refresh_from_db()
        session.refresh_from_db()
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIsNone(table.qr_token_digest)
        self.assertIsNone(table.qr_token_expires_at)
        self.assertEqual(response.data["qr_status"], "inactive")
        self.assertFalse(response.data["has_qr_code"])
        self.assertTrue(session.is_valid)
        with self.assertRaises(InvalidTableCredentials):
            resolve_qr_table(raw_token)

    def test_manager_can_revoke_all_qrs_without_revoking_active_sessions(self):
        first = self.create_table("37")
        first_token = first.rotate_qr_token()
        second = self.create_table("38")
        second_token = second.rotate_qr_token()
        first_session, _first_session_token = create_table_session(first)
        second_session, _second_session_token = create_table_session(second)

        response = self.client.post(
            reverse("management:tables-qr-revoke-all"),
            {},
            format="json",
        )

        first.refresh_from_db()
        second.refresh_from_db()
        first_session.refresh_from_db()
        second_session.refresh_from_db()
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["revoked_count"], 2)
        self.assertIsNotNone(response.data["revoked_at"])
        self.assertIsNone(first.qr_token_digest)
        self.assertIsNone(second.qr_token_digest)
        self.assertIsNone(first.qr_token_expires_at)
        self.assertIsNone(second.qr_token_expires_at)
        self.assertTrue(first_session.is_valid)
        self.assertTrue(second_session.is_valid)
        with self.assertRaises(InvalidTableCredentials):
            resolve_qr_table(first_token)
        with self.assertRaises(InvalidTableCredentials):
            resolve_qr_table(second_token)

    def test_non_manager_cannot_revoke_all_qrs(self):
        customer = User.objects.create_user(
            phone_number="+989120000103",
            staff_role=User.StaffRole.CUSTOMER,
        )
        self.client.force_authenticate(user=customer)
        response = self.client.post(
            reverse("management:tables-qr-revoke-all"),
            {},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_deactivation_revokes_active_sessions(self):
        table = self.create_table("32")
        session, _token = create_table_session(table)

        response = self.client.post(
            reverse(
                "management:tables-deactivate",
                kwargs={"table_id": table.pk},
            ),
            {},
            format="json",
        )

        table.refresh_from_db()
        session.refresh_from_db()
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertFalse(table.is_active)
        self.assertEqual(session.status, TableSession.Status.REVOKED)
        self.assertIsNotNone(session.revoked_at)

    def test_activation_does_not_restore_revoked_sessions(self):
        table = self.create_table("33")
        session, _token = create_table_session(table)
        table.deactivate()

        response = self.client.post(
            reverse(
                "management:tables-activate",
                kwargs={"table_id": table.pk},
            ),
            {},
            format="json",
        )

        table.refresh_from_db()
        session.refresh_from_db()
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(table.is_active)
        self.assertEqual(session.status, TableSession.Status.REVOKED)

    def test_delete_is_not_supported(self):
        table = self.create_table("34")
        response = self.client.delete(self.detail_url(table))
        self.assertEqual(response.status_code, status.HTTP_405_METHOD_NOT_ALLOWED)
        self.assertTrue(RestaurantTable.objects.filter(pk=table.pk).exists())

    def test_unauthenticated_user_cannot_manage_tables(self):
        self.client.force_authenticate(user=None)
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_non_manager_cannot_manage_tables(self):
        customer = User.objects.create_user(
            phone_number="+989120000102",
            staff_role=User.StaffRole.CUSTOMER,
        )
        self.client.force_authenticate(user=customer)
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
