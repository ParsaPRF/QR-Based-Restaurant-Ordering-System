import base64
from io import BytesIO

import qrcode

from django import forms
from django.shortcuts import render

from django import forms
from django.conf import settings
from django.contrib import admin, messages
from django.utils import timezone

from apps.tables.models import RestaurantTable, TableSession


class RestaurantTableAdminForm(forms.ModelForm):
    access_code = forms.RegexField(
        regex=r"\A[0-9]{6}\Z",
        required=False,
        strip=False,
        widget=forms.PasswordInput(render_value=False),
        label="Access code",
        help_text=(
            "Enter exactly 6 digits to set or replace the access code. "
            "Leave blank to keep the current code."
        ),
    )

    class Meta:
        model = RestaurantTable
        fields = ("table_number", "access_code")


@admin.register(RestaurantTable)
class RestaurantTableAdmin(admin.ModelAdmin):
    form = RestaurantTableAdminForm

    list_display = (
        "table_number",
        "is_active",
        "qr_configured",
        "access_code_configured",
        "deactivated_at",
        "created_at",
    )
    list_filter = ("is_active",)
    search_fields = ("table_number",)
    ordering = ("table_number",)
    actions = (
        "rotate_qr_token",
        "activate_tables",
        "deactivate_tables",
    )

    readonly_fields = (
        "id",
        "is_active",
        "qr_configured",
        "access_code_configured",
        "deactivated_at",
        "created_at",
        "updated_at",
    )

    @admin.display(boolean=True, description="QR configured")
    def qr_configured(self, obj):
        return bool(obj.qr_token_digest)

    @admin.display(boolean=True, description="Access code configured")
    def access_code_configured(self, obj):
        return bool(obj.access_code_hash)

    def save_model(self, request, obj, form, change):
        access_code = form.cleaned_data.get("access_code")

        super().save_model(request, obj, form, change)

        if access_code:
            obj.set_access_code(access_code)

    @admin.action(description="Rotate QR token for one selected table")
    def rotate_qr_token(self, request, queryset):
        if queryset.count() != 1:
            self.message_user(
                request,
                "Select exactly one table to generate its QR code.",
                level=messages.ERROR,
            )
            return

        table = queryset.first()
        raw_token = table.rotate_qr_token()

        frontend_base_url = getattr(
            settings,
            "FRONTEND_BASE_URL",
            "http://localhost:5173",
        ).rstrip("/")

        qr_url = f"{frontend_base_url}/q/{raw_token}"

        qr = qrcode.QRCode(
            version=None,
            error_correction=qrcode.constants.ERROR_CORRECT_M,
            box_size=10,
            border=4,
        )
        qr.add_data(qr_url)
        qr.make(fit=True)

        image = qr.make_image(
            fill_color="black",
            back_color="white",
        )

        buffer = BytesIO()
        image.save(buffer, format="PNG")

        qr_data_uri = (
            "data:image/png;base64,"
            + base64.b64encode(buffer.getvalue()).decode("ascii")
        )

        return render(
            request,
            "admin/tables/restauranttable/qr_code.html",
            {
                "title": f"QR Code - Table {table.table_number}",
                "table": table,
                "qr_url": qr_url,
                "qr_data_uri": qr_data_uri,
            },
        )
       
    @admin.action(description="Deactivate selected tables")
    def deactivate_tables(self, request, queryset):
        count = 0

        for table in queryset:
            table.deactivate()
            count += 1

        self.message_user(
            request,
            f"{count} table(s) deactivated. Active sessions were revoked.",
            level=messages.SUCCESS,
        )

    @admin.action(description="Activate selected tables")
    def activate_tables(self, request, queryset):
        count = 0

        for table in queryset:
            table.activate()
            count += 1

        self.message_user(
            request,
            f"{count} table(s) activated.",
            level=messages.SUCCESS,
        )


@admin.register(TableSession)
class TableSessionAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "table",
        "customer",
        "status",
        "created_at",
        "last_activity_at",
        "expires_at",
        "revoked_at",
    )
    list_filter = ("status", "created_at", "expires_at")
    search_fields = (
        "table__table_number",
        "customer__phone_number",
    )
    date_hierarchy = "created_at"
    ordering = ("-created_at",)
    actions = ("revoke_selected_sessions",)

    readonly_fields = (
        "id",
        "table",
        "customer",
        "status",
        "created_at",
        "last_activity_at",
        "expires_at",
        "revoked_at",
    )

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

    @admin.action(description="Revoke selected active sessions")
    def revoke_selected_sessions(self, request, queryset):
        updated = queryset.filter(
            status=TableSession.Status.ACTIVE,
        ).update(
            status=TableSession.Status.REVOKED,
            revoked_at=timezone.now(),
        )

        self.message_user(
            request,
            f"{updated} active session(s) revoked.",
            level=messages.SUCCESS,
        )