from django.contrib import admin

from .models import (
    Addon,
    Category,
    Ingredient,
    MenuItem,
    MenuItemAddon,
    MenuItemIngredient,
)


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "icon", "is_active", "sort_order")
    list_filter = ("is_active", "icon")
    search_fields = ("name", "slug")
    ordering = ("sort_order", "name")


@admin.register(Addon)
class AddonAdmin(admin.ModelAdmin):
    list_display = ("name", "is_active", "created_at")
    list_filter = ("is_active",)
    search_fields = ("name",)
    ordering = ("name",)


@admin.register(Ingredient)
class IngredientAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "is_active", "updated_at")
    list_filter = ("is_active",)
    search_fields = ("name", "slug", "description")
    prepopulated_fields = {"slug": ("name",)}
    ordering = ("name",)


class MenuItemAddonInline(admin.TabularInline):
    model = MenuItemAddon
    extra = 0


class MenuItemIngredientInline(admin.TabularInline):
    model = MenuItemIngredient
    extra = 0
    autocomplete_fields = ("ingredient",)
    fields = ("ingredient", "quantity", "unit", "is_optional", "sort_order")


@admin.register(MenuItem)
class MenuItemAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "category",
        "price",
        "is_available",
        "sort_order",
    )
    list_filter = ("category", "is_available")
    search_fields = ("name", "description", "category__name")
    list_select_related = ("category",)
    ordering = ("sort_order", "name")
    inlines = [MenuItemAddonInline, MenuItemIngredientInline]
    readonly_fields = ("created_at", "updated_at")
