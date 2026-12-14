from django.contrib import admin

from apps.payments.models import Payment, PaymentAttempt


class PaymentAttemptInline(admin.TabularInline):
    model = PaymentAttempt
    extra = 0
    readonly_fields = (
        "attempt_number",
        "idempotency_key",
        "provider",
        "provider_authority",
        "provider_reference",
        "provider_amount",
        "provider_amount_unit",
        "status",
        "verified_at",
    )


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "order",
        "amount",
        "currency",
        "status",
        "provider",
        "created_at",
    )
    list_filter = ("status", "provider", "created_at")
    search_fields = ("id", "order__id")
    list_select_related = ("order",)
    readonly_fields = (
        "order",
        "amount",
        "currency",
        "status",
        "provider",
        "paid_at",
        "created_at",
        "updated_at",
    )
    inlines = [PaymentAttemptInline]


@admin.register(PaymentAttempt)
class PaymentAttemptAdmin(admin.ModelAdmin):
    list_display = (
        "payment",
        "attempt_number",
        "provider",
        "status",
        "provider_reference",
        "created_at",
    )
    list_filter = ("provider", "status")
    search_fields = (
        "idempotency_key",
        "provider_reference",
        "payment__id",
    )
    readonly_fields = (
        "payment",
        "attempt_number",
        "idempotency_key",
        "provider",
        "provider_authority",
        "provider_reference",
        "provider_amount",
        "provider_amount_unit",
        "status",
        "request_payload_redacted",
        "response_payload_redacted",
        "verified_at",
        "created_at",
        "updated_at",
    )
