from django.core.validators import MinValueValidator
from django.db import models
from django.db.models import Q
from decimal import Decimal

CATEGORY_ICON_CHOICES = [
    ("utensils", "Utensils"),
    ("pizza", "Pizza"),
    ("coffee", "Coffee"),
    ("salad", "Salad"),
]

INGREDIENT_UNIT_CHOICES = [
    ("g", "Gram (g)"),
    ("kg", "Kilogram (kg)"),
    ("ml", "Milliliter (ml)"),
    ("l", "Liter (l)"),
    ("pcs", "Piece (pcs)"),
    ("tbsp", "Tablespoon (tbsp)"),
]


class Category(models.Model):
    name = models.CharField(max_length=100)
    slug = models.SlugField(max_length=100, unique=True)
    icon = models.CharField(
        max_length=32,
        choices=CATEGORY_ICON_CHOICES,
        default="utensils",
    )
    is_active = models.BooleanField(default=True)
    sort_order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["sort_order", "name"]
        verbose_name = "Category"
        verbose_name_plural = "Categories"

    def __str__(self):
        return self.name


class Addon(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]
        verbose_name = "Addon"
        verbose_name_plural = "Addons"

    def __str__(self):
        return self.name


class Ingredient(models.Model):
    name = models.CharField(max_length=100)
    slug = models.SlugField(max_length=120, unique=True)
    description = models.TextField(blank=True)
    image = models.ImageField(
        upload_to="ingredients/",
        null=True,
        blank=True,
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]
        verbose_name = "Ingredient"
        verbose_name_plural = "Ingredients"

    def __str__(self):
        return self.name


class MenuItem(models.Model):
    category = models.ForeignKey(
        Category,
        on_delete=models.PROTECT,
        related_name="items",
    )
    name = models.CharField(max_length=150)
    description = models.TextField(blank=True)
    price = models.DecimalField(
        max_digits=12,
        decimal_places=0,
        validators=[MinValueValidator(0)],
    )
    image = models.ImageField(
        upload_to="menu-items/",
        null=True,
        blank=True,
    )
    is_available = models.BooleanField(default=True)
    sort_order = models.PositiveIntegerField(default=0)
    addons = models.ManyToManyField(
        Addon,
        through="MenuItemAddon",
        related_name="menu_items",
        blank=True,
    )
    ingredients = models.ManyToManyField(
        Ingredient,
        through="MenuItemIngredient",
        related_name="menu_items",
        blank=True,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["sort_order", "name"]
        verbose_name = "Menu Item"
        verbose_name_plural = "Menu Items"
        constraints = [
            models.CheckConstraint(
                condition=Q(price__gte=0),
                name="catalog_item_price_nonneg",
            ),
        ]
        indexes = [
            models.Index(
                fields=["category", "is_available"],
                name="catalog_item_cat_avail_idx",
            ),
        ]

    def __str__(self):
        return self.name


class MenuItemAddon(models.Model):
    menu_item = models.ForeignKey(
        MenuItem,
        on_delete=models.CASCADE,
        related_name="addon_links",
    )
    addon = models.ForeignKey(
        Addon,
        on_delete=models.PROTECT,
        related_name="menu_item_links",
    )
    price = models.DecimalField(
        max_digits=12,
        decimal_places=0,
        validators=[MinValueValidator(0)],
    )
    is_available = models.BooleanField(default=True)
    sort_order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["sort_order", "addon__name"]
        verbose_name = "Menu Item Addon"
        verbose_name_plural = "Menu Item Addons"
        constraints = [
            models.UniqueConstraint(
                fields=["menu_item", "addon"],
                name="catalog_unique_item_addon",
            ),
            models.CheckConstraint(
                condition=Q(price__gte=0),
                name="catalog_link_price_nonneg",
            ),
        ]

    def __str__(self):
        return f"{self.menu_item.name} - {self.addon.name}"


class MenuItemIngredient(models.Model):
    menu_item = models.ForeignKey(
        MenuItem,
        on_delete=models.CASCADE,
        related_name="ingredient_links",
    )
    ingredient = models.ForeignKey(
        Ingredient,
        on_delete=models.PROTECT,
        related_name="menu_item_links",
    )
    quantity = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))],
    )
    unit = models.CharField(
        max_length=8,
        choices=INGREDIENT_UNIT_CHOICES,
    )
    is_optional = models.BooleanField(default=False)
    sort_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["sort_order", "ingredient__name"]
        verbose_name = "Menu Item Ingredient"
        verbose_name_plural = "Menu Item Ingredients"
        constraints = [
            models.UniqueConstraint(
                fields=["menu_item", "ingredient"],
                name="catalog_unique_item_ingredient",
            ),
            models.CheckConstraint(
                condition=Q(quantity__gt=0),
                name="catalog_item_ingredient_qty_pos",
            ),
        ]

    def __str__(self):
        return f"{self.menu_item.name} - {self.ingredient.name}"
