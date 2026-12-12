from decimal import Decimal

from django.urls import reverse

from rest_framework import status
from rest_framework.test import APITestCase

from .models import (
    Addon,
    Category,
    MenuItem,
    MenuItemAddon,
)


class PublicCatalogAPITests(APITestCase):

    def setUp(self):
        self.category = Category.objects.create(
            name="کباب",
            slug="kebab",
        )

        self.addon = Addon.objects.create(
            name="پنیر اضافه",
        )

        self.item = MenuItem.objects.create(
            category=self.category,
            name="چلو جوجه کباب",
            description="جوجه کباب زعفرانی",
            price=Decimal("285000"),
        )

        MenuItemAddon.objects.create(
            menu_item=self.item,
            addon=self.addon,
            price=Decimal("30000"),
        )

    def test_public_menu_returns_categories_and_items(self):
        response = self.client.get(
            reverse("catalog:public-menu")
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        self.assertEqual(len(response.data["categories"]), 1)
        self.assertEqual(len(response.data["items"]), 1)

        item = response.data["items"][0]

        self.assertEqual(item["id"], self.item.pk)
        self.assertEqual(item["name"], self.item.name)
        self.assertEqual(item["category_id"], self.category.pk)
        self.assertEqual(item["price"], "285000")

    def test_public_menu_returns_item_addons(self):
        response = self.client.get(
            reverse("catalog:public-menu")
        )

        item = response.data["items"][0]
        addon = item["addons"][0]

        self.assertEqual(addon["id"], self.addon.pk)
        self.assertEqual(addon["name"], self.addon.name)
        self.assertEqual(addon["price"], "30000")

    def test_unavailable_items_are_hidden(self):
        unavailable_item = MenuItem.objects.create(
            category=self.category,
            name="غذای ناموجود",
            price=Decimal("100000"),
            is_available=False,
        )

        response = self.client.get(
            reverse("catalog:public-menu")
        )

        item_ids = [
            item["id"]
            for item in response.data["items"]
        ]

        self.assertNotIn(unavailable_item.pk, item_ids)

    def test_inactive_categories_and_their_items_are_hidden(self):
        inactive_category = Category.objects.create(
            name="دسته غیرفعال",
            slug="inactive",
            is_active=False,
        )

        inactive_item = MenuItem.objects.create(
            category=inactive_category,
            name="غذای دسته غیرفعال",
            price=Decimal("100000"),
        )

        response = self.client.get(
            reverse("catalog:public-menu")
        )

        category_ids = [
            category["id"]
            for category in response.data["categories"]
        ]

        item_ids = [
            item["id"]
            for item in response.data["items"]
        ]

        self.assertNotIn(inactive_category.pk, category_ids)
        self.assertNotIn(inactive_item.pk, item_ids)

    def test_inactive_addons_are_hidden(self):
        inactive_addon = Addon.objects.create(
            name="افزودنی غیرفعال",
            is_active=False,
        )

        MenuItemAddon.objects.create(
            menu_item=self.item,
            addon=inactive_addon,
            price=Decimal("20000"),
        )

        response = self.client.get(
            reverse("catalog:public-menu")
        )

        addons = response.data["items"][0]["addons"]

        addon_ids = [
            addon["id"]
            for addon in addons
        ]

        self.assertNotIn(inactive_addon.pk, addon_ids)

    def test_item_detail_returns_item(self):
        response = self.client.get(
            reverse(
                "catalog:public-menu-item-detail",
                kwargs={"pk": self.item.pk},
            )
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        self.assertEqual(
            response.data["id"],
            self.item.pk,
        )

    def test_unavailable_item_detail_returns_404(self):
        self.item.is_available = False
        self.item.save(update_fields=["is_available"])

        response = self.client.get(
            reverse(
                "catalog:public-menu-item-detail",
                kwargs={"pk": self.item.pk},
            )
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND,
        )