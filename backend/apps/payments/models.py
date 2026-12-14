import uuid
from decimal import Decimal

from django.core.validators import MinValueValidator
from django.db import models
from django.db.models import Q


class Payment(models.Model):
    class Status(models.TextChoices):
        PENDING = "PENDING", "Pending"
        SUCCESS = "SUCCESS", "Success"
        FAILED = "FAILED", "Failed"
        CANCELLED = "CANCELLED", "Cancelled"
        UNKNOWN = "UNKNOWN", "Unknown"

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    order = models.OneToOneField(
        "orders.Order",
        on_delete=models.PROTECT,
        related_name="payment",
    )

    amount = models.DecimalField(
        max_digits=15,
        decimal_places=0,
        validators=[MinValueValidator(Decimal("0"))],
    )

    currency = models.CharField(
        max_length=5,
        default="TOMAN",
        choices=[("TOMAN", "Toman")],
    )

    status = models.CharField(
        max_length=10,
        choices=Status.choices,
        default=Status.PENDING,
    )

    # Empty until a gateway provider is selected and payment is initiated.
    provider = models.CharField(
        max_length=64,
        blank=True,
        default="",
    )

    paid_at = models.DateTimeField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        constraints = [
            models.CheckConstraint(
                condition=Q(amount__gte=0),
                name="payments_amount_nonneg",
            ),
        ]

    def __str__(self):
        return f"Payment {self.pk} - {self.status}"


class PaymentAttempt(models.Model):
    class Status(models.TextChoices):
        INITIATED = "INITIATED", "Initiated"
        REDIRECTED = "REDIRECTED", "Redirected"
        VERIFYING = "VERIFYING", "Verifying"
        SUCCESS = "SUCCESS", "Success"
        FAILED = "FAILED", "Failed"
        UNKNOWN = "UNKNOWN", "Unknown"

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    payment = models.ForeignKey(
        Payment,
        on_delete=models.PROTECT,
        related_name="attempts",
    )

    attempt_number = models.PositiveIntegerField()

    idempotency_key = models.CharField(
        max_length=128,
        unique=True,
    )

    provider = models.CharField(max_length=64)

    provider_authority = models.CharField(
        max_length=128,
        unique=True,
        null=True,
        blank=True,
        default=None,
    )
    provider_reference = models.CharField(
        max_length=128,
        null=True,
        blank=True,
        default=None,
    )

    provider_amount = models.DecimalField(
        max_digits=18,
        decimal_places=0,
        null=True,
        blank=True,
        validators=[MinValueValidator(Decimal("0"))],
    )

    provider_amount_unit = models.CharField(
        max_length=10,
        blank=True,
        default="",
    )

    status = models.CharField(
        max_length=10,
        choices=Status.choices,
        default=Status.INITIATED,
    )

    request_payload_redacted = models.JSONField(null=True, blank=True)
    response_payload_redacted = models.JSONField(null=True, blank=True)

    verified_at = models.DateTimeField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["payment", "attempt_number"]
        constraints = [
            models.UniqueConstraint(
                fields=["payment", "attempt_number"],
                name="payments_unique_attempt_number",
            ),
            models.UniqueConstraint(
                fields=["provider", "provider_reference"],
                condition=Q(provider_reference__isnull=False) & ~Q(provider_reference=""),
                name="payments_provider_reference_uniq",
            ),
            models.CheckConstraint(
                condition=(
                    Q(provider_amount__isnull=True)
                    | Q(provider_amount__gte=0)
                ),
                name="payments_provider_amount_nonneg",
            ),
        ]

    def __str__(self):
        return f"Payment attempt {self.attempt_number} - {self.status}"
