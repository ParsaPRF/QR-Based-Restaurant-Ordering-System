from decimal import Decimal

from django.urls import reverse

from rest_framework import status
from rest_framework.test import APITestCase

from .models import (
    Addon,
    Category,
    Ingredient,
    MenuItem,
    MenuItemAddon,
    MenuItemIngredient,
)


class PublicCatalogAPITests(APITestCase):
    def setUp(self):
        self.category = Category.objects.create(name="کباب", slug="kebab")
        self.addon = Addon.objects.create(name="پنیر اضافه")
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
        self.ingredient = Ingredient.objects.create(
            name="Mushroom",
            slug="mushroom",
            description="Fresh mushroom",
        )
        MenuItemIngredient.objects.create(
            menu_item=self.item,
            ingredient=self.ingredient,
            quantity=Decimal("45.00"),
            unit="g",
            is_optional=False,
            sort_order=1,
        )

    def test_public_menu_returns_categories_and_items(self):
        response = self.client.get(reverse("catalog:public-menu"))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["categories"]), 1)
        self.assertEqual(len(response.data["items"]), 1)
        item = response.data["items"][0]
        self.assertEqual(item["id"], self.item.pk)
        self.assertEqual(item["name"], self.item.name)
        self.assertEqual(item["category_id"], self.category.pk)
        self.assertEqual(item["price"], "285000")

    def test_public_menu_returns_item_addons(self):
        response = self.client.get(reverse("catalog:public-menu"))
        addon = response.data["items"][0]["addons"][0]
        self.assertEqual(addon["id"], self.addon.pk)
        self.assertEqual(addon["name"], self.addon.name)
        self.assertEqual(addon["price"], "30000")

    def test_public_menu_returns_item_ingredients(self):
        response = self.client.get(reverse("catalog:public-menu"))
        ingredient = response.data["items"][0]["ingredients"][0]
        self.assertEqual(ingredient["id"], self.ingredient.pk)
        self.assertEqual(ingredient["name"], "Mushroom")
        self.assertEqual(ingredient["slug"], "mushroom")
        self.assertEqual(ingredient["quantity"], "45.00")
        self.assertEqual(ingredient["unit"], "g")
        self.assertFalse(ingredient["is_optional"])

    def test_inactive_ingredients_are_hidden_from_public_menu(self):
        inactive = Ingredient.objects.create(
            name="Inactive ingredient",
            slug="inactive-ingredient",
            is_active=False,
        )
        MenuItemIngredient.objects.create(
            menu_item=self.item,
            ingredient=inactive,
            quantity=Decimal("5"),
            unit="g",
        )
        response = self.client.get(reverse("catalog:public-menu"))
        ingredients = response.data["items"][0]["ingredients"]
        ingredient_ids = [row["id"] for row in ingredients]
        self.assertNotIn(inactive.pk, ingredient_ids)

    def test_unavailable_items_are_hidden(self):
        unavailable_item = MenuItem.objects.create(
            category=self.category,
            name="غذای ناموجود",
            price=Decimal("100000"),
            is_available=False,
        )
        response = self.client.get(reverse("catalog:public-menu"))
        item_ids = [item["id"] for item in response.data["items"]]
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
        response = self.client.get(reverse("catalog:public-menu"))
        category_ids = [row["id"] for row in response.data["categories"]]
        item_ids = [row["id"] for row in response.data["items"]]
        self.assertNotIn(inactive_category.pk, category_ids)
        self.assertNotIn(inactive_item.pk, item_ids)

    def test_unavailable_item_addon_links_are_hidden(self):
        unavailable_addon = Addon.objects.create(name="افزودنی ناموجود")
        MenuItemAddon.objects.create(
            menu_item=self.item,
            addon=unavailable_addon,
            price=Decimal("15000"),
            is_available=False,
        )

        response = self.client.get(reverse("catalog:public-menu"))
        addon_ids = [row["id"] for row in response.data["items"][0]["addons"]]
        self.assertNotIn(unavailable_addon.pk, addon_ids)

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
        response = self.client.get(reverse("catalog:public-menu"))
        addons = response.data["items"][0]["addons"]
        addon_ids = [addon["id"] for addon in addons]
        self.assertNotIn(inactive_addon.pk, addon_ids)

    def test_item_detail_returns_item_and_ingredients(self):
        response = self.client.get(
            reverse(
                "catalog:public-menu-item-detail",
                kwargs={"pk": self.item.pk},
            )
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["id"], self.item.pk)
        self.assertEqual(response.data["ingredients"][0]["id"], self.ingredient.pk)
    def test_inactive_ingredients_are_hidden_from_item_detail(self):
        inactive = Ingredient.objects.create(
            name="Inactive ingredient",
            slug="inactive-ingredient",
            is_active=False,
        )
        MenuItemIngredient.objects.create(
            menu_item=self.item,
            ingredient=inactive,
            quantity=Decimal("5"),
            unit="g",
        )

        response = self.client.get(
            reverse(
                "catalog:public-menu-item-detail",
                kwargs={"pk": self.item.pk},
            )
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        ingredient_ids = [
            row["id"] for row in response.data["ingredients"]
        ]
        self.assertNotIn(inactive.pk, ingredient_ids)

    def test_unavailable_item_detail_returns_404(self):
        self.item.is_available = False
        self.item.save(update_fields=["is_available"])
        response = self.client.get(
            reverse(
                "catalog:public-menu-item-detail",
                kwargs={"pk": self.item.pk},
            )
        )
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
