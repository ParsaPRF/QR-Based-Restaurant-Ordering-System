from decimal import Decimal

from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from apps.catalog.models import Addon, Category, MenuItem, MenuItemAddon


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
                addons_response = self.client.get(
                    reverse("management:catalog-addons")
                )
                self.assertEqual(
                    addons_response.status_code,
                    status.HTTP_403_FORBIDDEN,
                )

    def test_unauthenticated_user_cannot_access_catalog_management(self):
        self.client.force_authenticate(user=None)
        response = self.client.get(self.items_url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_manager_can_create_list_and_patch_addons(self):
        addons_url = reverse("management:catalog-addons")
        create_response = self.client.post(
            addons_url,
            {
                "name": "پنیر گیاهی",
                "description": "افزودنی پنیر گیاهی",
                "is_active": True,
            },
            format="json",
        )

        self.assertEqual(create_response.status_code, status.HTTP_201_CREATED)
        addon_id = create_response.data["id"]
        self.assertNotIn("price", create_response.data)

        list_response = self.client.get(addons_url, {"search": "پنیر"})
        self.assertEqual(list_response.status_code, status.HTTP_200_OK)
        self.assertEqual([row["id"] for row in list_response.data], [addon_id])

        detail_url = reverse(
            "management:catalog-addon-detail",
            kwargs={"pk": addon_id},
        )
        patch_response = self.client.patch(
            detail_url,
            {"is_active": False, "description": "فعلاً غیرفعال"},
            format="json",
        )
        self.assertEqual(patch_response.status_code, status.HTTP_200_OK)
        self.assertFalse(patch_response.data["is_active"])
        self.assertEqual(patch_response.data["description"], "فعلاً غیرفعال")

        delete_response = self.client.delete(detail_url)
        self.assertEqual(delete_response.status_code, status.HTTP_405_METHOD_NOT_ALLOWED)
        self.assertTrue(Addon.objects.filter(pk=addon_id).exists())

    def test_manager_can_create_item_with_addons_using_multipart_payload(self):
        cheese = Addon.objects.create(name="پنیر")
        response = self.client.post(
            self.items_url,
            {
                "category_id": str(self.category.pk),
                "name": "برگر با پنیر",
                "description": "برگر با افزودنی پنیر",
                "price": "310000",
                "is_available": "true",
                "sort_order": "0",
                "addon_links": (
                    '[{"addon_id": %d, "price": "25000", "sort_order": 0}]'
                ) % cheese.pk,
            },
            format="multipart",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        created_item = MenuItem.objects.get(name="برگر با پنیر")
        link = MenuItemAddon.objects.get(menu_item=created_item, addon=cheese)
        self.assertEqual(link.price, Decimal("25000"))
        self.assertTrue(link.is_available)

    def test_manager_can_assign_addons_to_item_using_multipart_payload(self):
        cheese = Addon.objects.create(name="پنیر")
        mushroom = Addon.objects.create(name="قارچ")
        response = self.client.patch(
            reverse(
                "management:catalog-item-detail",
                kwargs={"pk": self.item.pk},
            ),
            {
                "addon_links": (
                    '[{"addon_id": %d, "price": "35000", "sort_order": 0}, '
                    '{"addon_id": %d, "price": "45000", "sort_order": 1}]'
                ) % (cheese.pk, mushroom.pk),
            },
            format="multipart",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["addons"]), 2)
        self.assertEqual(
            {row["id"]: row["price"] for row in response.data["addons"]},
            {cheese.pk: "35000", mushroom.pk: "45000"},
        )
        self.assertEqual(
            MenuItemAddon.objects.filter(menu_item=self.item, is_available=True).count(),
            2,
        )

    def test_unselected_addon_link_is_disabled_not_deleted(self):
        cheese = Addon.objects.create(name="پنیر")
        mushroom = Addon.objects.create(name="قارچ")
        old_link = MenuItemAddon.objects.create(
            menu_item=self.item,
            addon=cheese,
            price=Decimal("35000"),
        )
        response = self.client.patch(
            reverse(
                "management:catalog-item-detail",
                kwargs={"pk": self.item.pk},
            ),
            {
                "addon_links": [
                    {
                        "addon_id": mushroom.pk,
                        "price": "45000",
                        "is_available": True,
                        "sort_order": 0,
                    }
                ]
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        old_link.refresh_from_db()
        self.assertFalse(old_link.is_available)
        self.assertTrue(
            MenuItemAddon.objects.filter(pk=old_link.pk).exists()
        )
        self.assertTrue(
            MenuItemAddon.objects.filter(
                menu_item=self.item,
                addon=mushroom,
                is_available=True,
            ).exists()
        )

    def test_duplicate_addon_links_are_rejected(self):
        cheese = Addon.objects.create(name="پنیر")
        response = self.client.patch(
            reverse(
                "management:catalog-item-detail",
                kwargs={"pk": self.item.pk},
            ),
            {
                "addon_links": [
                    {"addon_id": cheese.pk, "price": "35000"},
                    {"addon_id": cheese.pk, "price": "40000"},
                ]
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertFalse(
            self.item.addon_links.filter(addon=cheese).exists()
        )
