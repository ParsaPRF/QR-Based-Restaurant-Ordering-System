from django.contrib import admin

from apps.restaurant_settings.models import RestaurantSettings


@admin.register(RestaurantSettings)
class RestaurantSettingsAdmin(admin.ModelAdmin):
    list_display = (
        "restaurant_name",
        "orders_enabled",
        "opening_time",
        "closing_time",
        "timezone",
        "updated_at",
    )
    fieldsets = (
        (
            "Brand identity",
            {
                "fields": (
                    "restaurant_name",
                    "logo",
                    "tagline",
                    "description",
                    "about_us",
                    "hero_image",
                    "about_image",
                )
            },
        ),
        (
            "Contact information",
            {
                "fields": (
                    "address",
                    "phone",
                    "email",
                    "map_url",
                )
            },
        ),
        (
            "Operational settings",
            {
                "fields": (
                    "orders_enabled",
                    "opening_time",
                    "closing_time",
                    "timezone",
                )
            },
        ),
        (
            "Metadata",
            {
                "fields": ("updated_at",)
            },
        ),
    )
    readonly_fields = ("updated_at",)

    def has_add_permission(self, request):
        return (
            not RestaurantSettings.objects.filter(pk=1).exists()
            and super().has_add_permission(request)
        )

    def has_delete_permission(self, request, obj=None):
        return False
