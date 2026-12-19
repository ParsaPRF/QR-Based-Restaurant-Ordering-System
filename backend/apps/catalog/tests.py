from decimal import Decimal

from django.db import IntegrityError, transaction
from django.db.models.deletion import ProtectedError
from django.test import TestCase

from apps.catalog.models import (
    Addon,
    Category,
    Ingredient,
    MenuItem,
    MenuItemAddon,
    MenuItemIngredient,
)

from django.core.exceptions import ValidationError

class CatalogModelTests(TestCase):
    def setUp(self):
        self.category = Category.objects.create(
            name="کباب",
            slug="kebab",
        )
        self.addon = Addon.objects.create(name="پنیر اضافه")
        self.item = MenuItem.objects.create(
            category=self.category,
            name="چلو جوجه کباب",
            price=Decimal("285000"),
        )
        self.item_addon = MenuItemAddon.objects.create(
            menu_item=self.item,
            addon=self.addon,
            price=Decimal("30000"),
        )

    def test_model_string_representations(self):
        self.assertEqual(str(self.category), "کباب")
        self.assertEqual(str(self.addon), "پنیر اضافه")
        self.assertEqual(str(self.item), "چلو جوجه کباب")
        self.assertEqual(str(self.item_addon), "چلو جوجه کباب - پنیر اضافه")

    def test_addon_can_have_different_prices_per_item(self):
        another_item = MenuItem.objects.create(
            category=self.category,
            name="ساندویچ",
            price=Decimal("200000"),
        )
        another_link = MenuItemAddon.objects.create(
            menu_item=another_item,
            addon=self.addon,
            price=Decimal("50000"),
        )
        self.assertEqual(self.item_addon.price, Decimal("30000"))
        self.assertEqual(another_link.price, Decimal("50000"))

    def test_duplicate_addon_for_same_item_is_rejected(self):
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                MenuItemAddon.objects.create(
                    menu_item=self.item,
                    addon=self.addon,
                    price=Decimal("40000"),
                )

    def test_negative_item_price_is_rejected(self):
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                MenuItem.objects.create(
                    category=self.category,
                    name="غذای نامعتبر",
                    price=Decimal("-1000"),
                )

    def test_category_with_items_cannot_be_deleted(self):
        with self.assertRaises(ProtectedError):
            self.category.delete()

    def test_addon_in_use_cannot_be_deleted(self):
        with self.assertRaises(ProtectedError):
            self.addon.delete()

    def test_deleting_item_removes_its_addon_links(self):
        self.item.delete()
        self.assertFalse(
            MenuItemAddon.objects.filter(pk=self.item_addon.pk).exists()
        )

    def test_ingredient_can_be_attached_to_a_menu_item(self):
        ingredient = Ingredient.objects.create(
            name="Mushroom",
            slug="mushroom",
        )
        link = MenuItemIngredient.objects.create(
            menu_item=self.item,
            ingredient=ingredient,
            quantity=Decimal("45.00"),
            unit="g",
        )
        self.assertEqual(link.quantity, Decimal("45.00"))
        self.assertEqual(link.unit, "g")
        self.assertFalse(link.is_optional)

    def test_duplicate_ingredient_for_same_item_is_rejected(self):
        ingredient = Ingredient.objects.create(
            name="Lentils",
            slug="lentils",
        )
        MenuItemIngredient.objects.create(
            menu_item=self.item,
            ingredient=ingredient,
            quantity=Decimal("35"),
            unit="g",
        )
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                MenuItemIngredient.objects.create(
                    menu_item=self.item,
                    ingredient=ingredient,
                    quantity=Decimal("40"),
                    unit="g",
                )

    def test_ingredient_in_use_cannot_be_deleted(self):
        ingredient = Ingredient.objects.create(
            name="Garlic",
            slug="garlic",
        )
        MenuItemIngredient.objects.create(
            menu_item=self.item,
            ingredient=ingredient,
            quantity=Decimal("2"),
            unit="pcs",
        )
        with self.assertRaises(ProtectedError):
            ingredient.delete()

    def test_deleting_item_removes_its_ingredient_links(self):
        ingredient = Ingredient.objects.create(
            name="Onion",
            slug="onion",
        )
        link = MenuItemIngredient.objects.create(
            menu_item=self.item,
            ingredient=ingredient,
            quantity=Decimal("10"),
            unit="g",
        )
        self.item.delete()
        self.assertFalse(MenuItemIngredient.objects.filter(pk=link.pk).exists())

    def test_ingredient_quantity_must_be_positive(self):
        ingredient = Ingredient.objects.create(
            name="Tomato",
            slug="tomato",
        )

        for quantity in (Decimal("0"), Decimal("-1")):
            with self.subTest(quantity=quantity):
                link = MenuItemIngredient(
                    menu_item=self.item,
                    ingredient=ingredient,
                    quantity=quantity,
                    unit="g",
                )

                with self.assertRaises(ValidationError):
                    link.full_clean()

    def test_ingredient_unit_must_be_valid_choice(self):
        ingredient = Ingredient.objects.create(
            name="Basil",
            slug="basil",
        )

        link = MenuItemIngredient(
            menu_item=self.item,
            ingredient=ingredient,
            quantity=Decimal("5"),
            unit="invalid",
        )

        with self.assertRaises(ValidationError):
            link.full_clean()