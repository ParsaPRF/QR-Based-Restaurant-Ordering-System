from django.contrib import admin

from .models import Addon, Category, MenuItem, MenuItemAddon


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


class MenuItemAddonInline(admin.TabularInline):
    model = MenuItemAddon
    extra = 0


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

    inlines = [MenuItemAddonInline]

    readonly_fields = ("created_at", "updated_at")