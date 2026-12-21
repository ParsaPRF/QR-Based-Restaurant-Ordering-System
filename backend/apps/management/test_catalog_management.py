from decimal import Decimal

from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from apps.catalog.models import Category, MenuItem


User = get_user_model()


class ManagementCatalogAPITests(APITestCase):
    def setUp(self):
        self.manager = User.objects.create_user(
            phone_number="+989121234601",
            staff_role="MANAGER",
        )
        self.category = Category.objects.create(
            name="برگر",
            slug="burgers",
        )
        self.item = MenuItem.objects.create(
            category=self.category,
            name="برگر گیاهی",
            description="برگر گیاهی با قارچ",
            price=Decimal("285000"),
        )
        self.items_url = reverse("management:catalog-items")
        self.categories_url = reverse("management:catalog-categories")
        self.client.force_authenticate(user=self.manager)

    def test_manager_can_list_items(self):
        response = self.client.get(self.items_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["id"], self.item.pk)
        self.assertEqual(response.data[0]["category_name"], self.category.name)

    def test_manager_can_search_and_filter_items(self):
        unavailable = MenuItem.objects.create(
            category=self.category,
            name="سالاد غیرفعال",
            price=Decimal("150000"),
            is_available=False,
        )

        search_response = self.client.get(self.items_url, {"search": "سالاد"})
        self.assertEqual(search_response.status_code, status.HTTP_200_OK)
        self.assertEqual([row["id"] for row in search_response.data], [unavailable.pk])

        filter_response = self.client.get(
            self.items_url,
            {"category_id": self.category.pk, "is_available": "false"},
        )
        self.assertEqual(filter_response.status_code, status.HTTP_200_OK)
        self.assertEqual([row["id"] for row in filter_response.data], [unavailable.pk])

    def test_invalid_item_filters_return_400(self):
        response = self.client.get(self.items_url, {"is_available": "sometimes"})
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_manager_can_create_item(self):
        response = self.client.post(
            self.items_url,
            {
                "category_id": self.category.pk,
                "name": "پیتزای سبزیجات",
                "description": "پیتزا با سبزیجات تازه",
                "price": "320000",
                "is_available": True,
                "sort_order": 2,
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(
            MenuItem.objects.filter(
                name="پیتزای سبزیجات",
                category=self.category,
                price=Decimal("320000"),
            ).exists()
        )

    def test_manager_can_patch_item(self):
        url = reverse(
            "management:catalog-item-detail",
            kwargs={"pk": self.item.pk},
        )
        response = self.client.patch(
            url,
            {"price": "310000", "is_available": False},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.item.refresh_from_db()
        self.assertEqual(self.item.price, Decimal("310000"))
        self.assertFalse(self.item.is_available)

    def test_manager_can_list_categories_including_inactive(self):
        inactive = Category.objects.create(
            name="دسته غیرفعال",
            slug="inactive-category",
            is_active=False,
        )

        response = self.client.get(self.categories_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)
        self.assertIn(inactive.pk, [row["id"] for row in response.data])

    def test_manager_can_create_category_without_explicit_slug(self):
        response = self.client.post(
            self.categories_url,
            {"name": "نوشیدنی‌ها", "icon": "coffee", "is_active": True},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        created = Category.objects.get(name="نوشیدنی‌ها")
        self.assertTrue(created.slug)

    def test_manager_can_patch_category(self):
        url = reverse(
            "management:catalog-category-detail",
            kwargs={"pk": self.category.pk},
        )
        response = self.client.patch(
            url,
            {"name": "برگرهای گیاهی", "is_active": False},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.category.refresh_from_db()
        self.assertEqual(self.category.name, "برگرهای گیاهی")
        self.assertFalse(self.category.is_active)

    def test_non_manager_roles_cannot_access_catalog_management(self):
        users = [
            User.objects.create_user(
                phone_number="+989121234602",
                staff_role="CUSTOMER",
            ),
            User.objects.create_user(
                phone_number="+989121234603",
                staff_role="KITCHEN",
            ),
            User.objects.create_user(
                phone_number="+989121234604",
                staff_role="SERVICE",
            ),
            User.objects.create_user(
                phone_number="+989121234605",
                staff_role="MANAGER",
                is_active=False,
            ),
        ]

        for user in users:
            with self.subTest(role=user.staff_role, is_active=user.is_active):
                self.client.force_authenticate(user=user)
                response = self.client.get(self.items_url)
                self.assertEqual(
                    response.status_code,
                    status.HTTP_403_FORBIDDEN,
                )

    def test_unauthenticated_user_cannot_access_catalog_management(self):
        self.client.force_authenticate(user=None)
        response = self.client.get(self.items_url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
