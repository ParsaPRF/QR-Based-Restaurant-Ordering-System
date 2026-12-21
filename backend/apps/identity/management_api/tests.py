from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from apps.customer_auth.services.customer import get_or_create_verified_customer


User = get_user_model()


class ManagementStaffAPITests(APITestCase):
    def setUp(self):
        self.manager = User.objects.create_user(
            phone_number="+989120000001",
            staff_role=User.StaffRole.MANAGER,
        )
        self.list_url = reverse("management:staff-list")
        self.client.force_authenticate(user=self.manager)

    def create_staff(self, suffix="002", role=User.StaffRole.KITCHEN, **kwargs):
        return User.objects.create_user(
            phone_number=f"+989120000{suffix}",
            first_name=kwargs.pop("first_name", "Ali"),
            last_name=kwargs.pop("last_name", "Ahmadi"),
            staff_role=role,
            **kwargs,
        )

    def test_manager_can_list_only_operational_staff(self):
        kitchen = self.create_staff("002")
        service = self.create_staff("003", User.StaffRole.SERVICE)
        self.create_staff("004", User.StaffRole.CUSTOMER)
        other_manager = self.create_staff("005", User.StaffRole.MANAGER)

        response = self.client.get(self.list_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 2)
        ids = {row["id"] for row in response.data["results"]}
        self.assertEqual(ids, {kitchen.pk, service.pk})
        self.assertNotIn(self.manager.pk, ids)
        self.assertNotIn(other_manager.pk, ids)

    def test_list_supports_search_role_active_filter_and_pagination(self):
        kitchen = self.create_staff("002", first_name="Ali")
        self.create_staff("003", User.StaffRole.SERVICE, first_name="Sara")
        inactive = self.create_staff("004", is_active=False)

        response = self.client.get(
            self.list_url,
            {"search": "Ali", "staff_role": "KITCHEN", "is_active": "true", "page_size": 1},
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 1)
        self.assertEqual(response.data["results"][0]["id"], kitchen.pk)
        self.assertNotEqual(response.data["results"][0]["id"], inactive.pk)

    def test_invalid_role_filter_is_rejected(self):
        response = self.client.get(self.list_url, {"staff_role": "MANAGER"})
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_invalid_active_filter_is_rejected(self):
        response = self.client.get(self.list_url, {"is_active": "sometimes"})
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_manager_can_provision_kitchen_account(self):
        response = self.client.post(
            self.list_url,
            {
                "phone_number": "+989120000010",
                "first_name": "Sara",
                "last_name": "Karimi",
                "staff_role": "KITCHEN",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        staff = User.objects.get(phone_number="+989120000010")
        self.assertEqual(staff.staff_role, User.StaffRole.KITCHEN)
        self.assertTrue(staff.is_active)
        self.assertIsNone(staff.phone_verified_at)
        self.assertFalse(staff.is_staff)
        self.assertFalse(staff.is_superuser)
        self.assertFalse(staff.has_usable_password())

    def test_manager_can_provision_service_account(self):
        response = self.client.post(
            self.list_url,
            {
                "phone_number": "+989120000011",
                "first_name": "Reza",
                "last_name": "Moradi",
                "staff_role": "SERVICE",
            },
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(
            User.objects.get(phone_number="+989120000011").staff_role,
            User.StaffRole.SERVICE,
        )

    def test_provisioning_existing_customer_returns_conflict_without_mutation(self):
        customer = User.objects.create_user(
            phone_number="+989120000012",
            staff_role=User.StaffRole.CUSTOMER,
            first_name="Existing",
        )

        response = self.client.post(
            self.list_url,
            {
                "phone_number": customer.phone_number,
                "first_name": "Changed",
                "last_name": "Name",
                "staff_role": "KITCHEN",
            },
            format="json",
        )

        customer.refresh_from_db()
        self.assertEqual(response.status_code, status.HTTP_409_CONFLICT)
        self.assertEqual(customer.staff_role, User.StaffRole.CUSTOMER)
        self.assertEqual(customer.first_name, "Existing")

    def test_duplicate_existing_staff_phone_returns_conflict(self):
        existing = self.create_staff("013")
        response = self.client.post(
            self.list_url,
            {
                "phone_number": existing.phone_number,
                "first_name": "Other",
                "last_name": "Person",
                "staff_role": "SERVICE",
            },
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_409_CONFLICT)

    def test_customer_or_manager_role_cannot_be_provisioned(self):
        for role in ("CUSTOMER", "MANAGER"):
            with self.subTest(role=role):
                response = self.client.post(
                    self.list_url,
                    {
                        "phone_number": "+989120000014" if role == "CUSTOMER" else "+989120000015",
                        "first_name": "Test",
                        "last_name": "User",
                        "staff_role": role,
                    },
                    format="json",
                )
                self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_forbidden_fields_are_rejected(self):
        response = self.client.post(
            self.list_url,
            {
                "phone_number": "+989120000016",
                "first_name": "Test",
                "last_name": "User",
                "staff_role": "KITCHEN",
                "is_superuser": True,
            },
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertFalse(User.objects.filter(phone_number="+989120000016").exists())

    def test_invalid_phone_is_rejected(self):
        response = self.client.post(
            self.list_url,
            {
                "phone_number": "091200000017",
                "first_name": "Test",
                "last_name": "User",
                "staff_role": "KITCHEN",
            },
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_manager_can_retrieve_staff_detail(self):
        staff = self.create_staff("018")
        response = self.client.get(reverse("management:staff-detail", kwargs={"user_id": staff.pk}))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["phone_number"], staff.phone_number)

    def test_accounts_outside_staff_scope_are_not_found(self):
        customer = self.create_staff("019", User.StaffRole.CUSTOMER)
        response = self.client.get(reverse("management:staff-detail", kwargs={"user_id": customer.pk}))
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_manager_can_update_names_without_revoking_tokens(self):
        staff = self.create_staff("020")
        initial_version = staff.token_version
        response = self.client.patch(
            reverse("management:staff-detail", kwargs={"user_id": staff.pk}),
            {"first_name": "Updated", "last_name": "Name"},
            format="json",
        )
        staff.refresh_from_db()
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(staff.first_name, "Updated")
        self.assertEqual(staff.token_version, initial_version)

    def test_role_change_increments_token_version(self):
        staff = self.create_staff("021")
        response = self.client.patch(
            reverse("management:staff-detail", kwargs={"user_id": staff.pk}),
            {"staff_role": "SERVICE"},
            format="json",
        )
        staff.refresh_from_db()
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(staff.staff_role, User.StaffRole.SERVICE)
        self.assertEqual(staff.token_version, 1)

    def test_deactivation_increments_token_version_and_keeps_account(self):
        staff = self.create_staff("022")
        response = self.client.patch(
            reverse("management:staff-detail", kwargs={"user_id": staff.pk}),
            {"is_active": False},
            format="json",
        )
        staff.refresh_from_db()
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertFalse(staff.is_active)
        self.assertEqual(staff.token_version, 1)
        self.assertTrue(User.objects.filter(pk=staff.pk).exists())

    def test_reactivation_also_increments_token_version(self):
        staff = self.create_staff("023", is_active=False)
        staff.token_version = 3
        staff.save(update_fields=["token_version"])
        response = self.client.patch(
            reverse("management:staff-detail", kwargs={"user_id": staff.pk}),
            {"is_active": True},
            format="json",
        )
        staff.refresh_from_db()
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(staff.is_active)
        self.assertEqual(staff.token_version, 4)

    def test_phone_number_and_django_privileges_cannot_be_changed(self):
        staff = self.create_staff("024")
        url = reverse("management:staff-detail", kwargs={"user_id": staff.pk})
        for payload in (
            {"phone_number": "+989120000025"},
            {"is_staff": True},
            {"is_superuser": True},
        ):
            with self.subTest(payload=payload):
                response = self.client.patch(url, payload, format="json")
                self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

        staff.refresh_from_db()
        self.assertEqual(staff.phone_number, "+989120000024")
        self.assertFalse(staff.is_staff)
        self.assertFalse(staff.is_superuser)

    def test_delete_is_not_supported(self):
        staff = self.create_staff("026")
        response = self.client.delete(reverse("management:staff-detail", kwargs={"user_id": staff.pk}))
        self.assertEqual(response.status_code, status.HTTP_405_METHOD_NOT_ALLOWED)
        self.assertTrue(User.objects.filter(pk=staff.pk).exists())

    def test_otp_verification_preserves_preprovisioned_staff_role(self):
        staff = self.create_staff("027", first_name="Neda")
        self.assertIsNone(staff.phone_verified_at)

        verified = get_or_create_verified_customer(staff.phone_number)
        staff.refresh_from_db()

        self.assertEqual(verified.pk, staff.pk)
        self.assertEqual(staff.staff_role, User.StaffRole.KITCHEN)
        self.assertIsNotNone(staff.phone_verified_at)

    def test_unauthenticated_user_cannot_list_or_create_staff(self):
        self.client.force_authenticate(user=None)
        get_response = self.client.get(self.list_url)
        post_response = self.client.post(self.list_url, {}, format="json")
        self.assertEqual(get_response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertEqual(post_response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_non_manager_roles_cannot_manage_staff(self):
        for index, role in enumerate(
            (User.StaffRole.CUSTOMER, User.StaffRole.KITCHEN, User.StaffRole.SERVICE),
            start=30,
        ):
            user = User.objects.create_user(
                phone_number=f"+989120000{index:03d}",
                staff_role=role,
            )
            self.client.force_authenticate(user=user)
            response = self.client.get(self.list_url)
            self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_inactive_manager_cannot_manage_staff(self):
        self.manager.is_active = False
        self.manager.save(update_fields=["is_active"])
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
