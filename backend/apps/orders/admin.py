from django.contrib import admin

from apps.orders.models import Order, OrderItem, OrderItemAddon


class OrderItemAddonInline(admin.TabularInline):
    model = OrderItemAddon
    extra = 0
    readonly_fields = (
        "addon_name_snapshot",
        "unit_price_snapshot",
        "quantity",
        "line_total",
    )


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = (
        "food_name_snapshot",
        "status",
        "unit_price_snapshot",
        "quantity",
        "line_total",
    )
    show_change_link = True


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "customer",
        "table",
        "status",
        "total",
        "created_at",
    )
    list_filter = ("status", "created_at")
    search_fields = (
        "id",
        "customer__phone_number",
        "table__table_number",
    )
    list_select_related = ("customer", "table")
    readonly_fields = (
        "customer",
        "table",
        "table_session",
        "status",
        "subtotal",
        "total",
        "currency",
        "created_at",
        "updated_at",
    )
    inlines = [OrderItemInline]


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = (
        "food_name_snapshot",
        "order",
        "quantity",
        "unit_price_snapshot",
        "line_total",
        "status",
    )
    list_select_related = ("order", "menu_item")
    readonly_fields = ("status",)
    inlines = [OrderItemAddonInline]
