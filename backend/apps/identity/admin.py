from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.forms import UserCreationForm

from .models import User


class CustomUserCreationForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = User
        fields = (
            "phone_number",
            "first_name",
            "last_name",
            "staff_role",
        )


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    add_form = CustomUserCreationForm

    ordering = ("phone_number",)

    list_display = (
        "phone_number",
        "first_name",
        "last_name",
        "staff_role",
        "is_staff",
        "is_active",
        "phone_verified_at",
    )

    list_filter = (
        "staff_role",
        "is_active",
        "is_staff",
        "is_superuser",
        "groups",
    )

    search_fields = (
        "phone_number",
        "first_name",
        "last_name",
        "email",
    )

    readonly_fields = (
        "last_login",
        "date_joined",
        "phone_verified_at",
    )

    filter_horizontal = (
        "groups",
        "user_permissions",
    )

    fieldsets = (
        (None, {
            "fields": ("phone_number", "password"),
        }),
        ("Personal Information", {
            "fields": (
                "first_name",
                "last_name",
                "email",
            ),
        }),
        ("Staff Access", {
            "fields": ("staff_role",),
        }),
        ("Permissions", {
            "fields": (
                "is_active",
                "is_staff",
                "is_superuser",
                "groups",
                "user_permissions",
            ),
        }),
        ("Important Dates", {
            "fields": (
                "last_login",
                "date_joined",
                "phone_verified_at",
            ),
        }),
    )

    add_fieldsets = (
        (None, {
            "classes": ("wide",),
            "fields": (
                "phone_number",
                "first_name",
                "last_name",
                "staff_role",
                "password1",
                "password2",
            ),
        }),
    )