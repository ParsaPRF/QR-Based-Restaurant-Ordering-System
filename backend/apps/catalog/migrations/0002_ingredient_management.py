import django.core.validators
import django.db.models.deletion
from django.db import migrations, models
from decimal import Decimal

class Migration(migrations.Migration):

    dependencies = [
        ("catalog", "0001_initial"),
    ]

    operations = [
        migrations.CreateModel(
            name="Ingredient",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                ("name", models.CharField(max_length=100)),
                ("slug", models.SlugField(max_length=120, unique=True)),
                ("description", models.TextField(blank=True)),
                (
                    "image",
                    models.ImageField(
                        blank=True,
                        null=True,
                        upload_to="ingredients/",
                    ),
                ),
                ("is_active", models.BooleanField(default=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
            ],
            options={
                "verbose_name": "Ingredient",
                "verbose_name_plural": "Ingredients",
                "ordering": ["name"],
            },
        ),
        migrations.CreateModel(
            name="MenuItemIngredient",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                (
                    "quantity",
                    models.DecimalField(
                        decimal_places=2,
                        max_digits=10,
                        validators=[django.core.validators.MinValueValidator(Decimal("0.01"))],
                    ),
                ),
                (
                    "unit",
                    models.CharField(
                        choices=[
                            ("g", "Gram (g)"),
                            ("kg", "Kilogram (kg)"),
                            ("ml", "Milliliter (ml)"),
                            ("l", "Liter (l)"),
                            ("pcs", "Piece (pcs)"),
                            ("tbsp", "Tablespoon (tbsp)"),
                        ],
                        max_length=8,
                    ),
                ),
                ("is_optional", models.BooleanField(default=False)),
                ("sort_order", models.PositiveIntegerField(default=0)),
                (
                    "ingredient",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.PROTECT,
                        related_name="menu_item_links",
                        to="catalog.ingredient",
                    ),
                ),
                (
                    "menu_item",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="ingredient_links",
                        to="catalog.menuitem",
                    ),
                ),
            ],
            options={
                "verbose_name": "Menu Item Ingredient",
                "verbose_name_plural": "Menu Item Ingredients",
                "ordering": ["sort_order", "ingredient__name"],
            },
        ),
        migrations.AddField(
            model_name="menuitem",
            name="ingredients",
            field=models.ManyToManyField(
                blank=True,
                related_name="menu_items",
                through="catalog.MenuItemIngredient",
                to="catalog.ingredient",
            ),
        ),
        migrations.AddConstraint(
            model_name="menuitemingredient",
            constraint=models.UniqueConstraint(
                fields=("menu_item", "ingredient"),
                name="catalog_unique_item_ingredient",
            ),
        ),
        migrations.AddConstraint(
            model_name="menuitemingredient",
            constraint=models.CheckConstraint(
                condition=models.Q(("quantity__gt", 0)),
                name="catalog_item_ingredient_qty_pos",
            ),
        ),
    ]
