import uuid
from decimal import Decimal

from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models
from django.db.models import Q


class Order(models.Model):
    class Status(models.TextChoices):
        PENDING_PAYMENT = "PENDING_PAYMENT", "Pending payment"
        QUEUED = "QUEUED", "Queued"
        IN_PREPARATION = "IN_PREPARATION", "In preparation"
        READY = "READY", "Ready"
        COMPLETED = "COMPLETED", "Completed"
        CANCELLATION_REQUESTED = "CANCELLATION_REQUESTED", "Cancellation requested"
        CANCELLED = "CANCELLED", "Cancelled"
        EXPIRED = "EXPIRED", "Expired"

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    customer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="orders",
    )

    idempotency_key = models.CharField(
        max_length=128,
        null=True,
        blank=True,
        default=None,
    )

    checkout_fingerprint = models.CharField(
        max_length=64,
        null=True,
        blank=True,
        default=None,
    )

    table = models.ForeignKey(
        "tables.RestaurantTable",
        on_delete=models.PROTECT,
        related_name="orders",
    )

    table_session = models.ForeignKey(
        "tables.TableSession",
        on_delete=models.PROTECT,
        related_name="orders",
    )

    status = models.CharField(
        max_length=32,
        choices=Status.choices,
        default=Status.PENDING_PAYMENT,
    )

    subtotal = models.DecimalField(
        max_digits=15,
        decimal_places=0,
        validators=[MinValueValidator(Decimal("0"))],
    )

    total = models.DecimalField(
        max_digits=15,
        decimal_places=0,
        validators=[MinValueValidator(Decimal("0"))],
    )

    currency = models.CharField(
        max_length=5,
        default="TOMAN",
        choices=[("TOMAN", "Toman")],
    )

    customer_note = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(
                fields=["customer", "-created_at"],
                name="orders_customer_created_idx",
            ),
            models.Index(
                fields=["status", "created_at"],
                name="orders_status_created_idx",
            ),
        ]
        constraints = [
            models.UniqueConstraint(
                fields=["customer", "idempotency_key"],
                condition=Q(idempotency_key__isnull=False) & ~Q(idempotency_key=""),
                name="orders_unique_customer_idempotency",
            ),
            models.CheckConstraint(
                condition=Q(subtotal__gte=0),
                name="orders_subtotal_nonneg",
            ),
            models.CheckConstraint(
                condition=Q(total__gte=0),
                name="orders_total_nonneg",
            ),
        ]

    def __str__(self):
        return f"Order {self.pk}"


class OrderItem(models.Model):
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name="items",
    )

    menu_item = models.ForeignKey(
        "catalog.MenuItem",
        on_delete=models.PROTECT,
        related_name="order_items",
    )

    food_name_snapshot = models.CharField(max_length=150)

    unit_price_snapshot = models.DecimalField(
        max_digits=15,
        decimal_places=0,
        validators=[MinValueValidator(Decimal("0"))],
    )

    quantity = models.PositiveIntegerField(
        validators=[MinValueValidator(1)],
    )

    # The food-only amount; add-on lines are stored separately.
    line_total = models.DecimalField(
        max_digits=15,
        decimal_places=0,
        validators=[MinValueValidator(Decimal("0"))],
    )

    special_instructions = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["created_at"]
        constraints = [
            models.CheckConstraint(
                condition=Q(unit_price_snapshot__gte=0),
                name="orders_item_price_nonneg",
            ),
            models.CheckConstraint(
                condition=Q(quantity__gte=1),
                name="orders_item_quantity_positive",
            ),
            models.CheckConstraint(
                condition=Q(line_total__gte=0),
                name="orders_item_total_nonneg",
            ),
        ]

    def __str__(self):
        return f"{self.food_name_snapshot} x {self.quantity}"


class OrderItemAddon(models.Model):
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    order_item = models.ForeignKey(
        OrderItem,
        on_delete=models.CASCADE,
        related_name="addons",
    )

    menu_item_addon = models.ForeignKey(
        "catalog.MenuItemAddon",
        on_delete=models.PROTECT,
        related_name="order_item_addons",
    )

    addon_name_snapshot = models.CharField(max_length=100)

    unit_price_snapshot = models.DecimalField(
        max_digits=15,
        decimal_places=0,
        validators=[MinValueValidator(Decimal("0"))],
    )

    # Quantity is the total add-on count across the parent OrderItem.
    quantity = models.PositiveIntegerField(
        validators=[MinValueValidator(1)],
    )

    line_total = models.DecimalField(
        max_digits=15,
        decimal_places=0,
        validators=[MinValueValidator(Decimal("0"))],
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["order_item", "menu_item_addon"],
                name="orders_unique_item_addon",
            ),
            models.CheckConstraint(
                condition=Q(unit_price_snapshot__gte=0),
                name="orders_addon_price_nonneg",
            ),
            models.CheckConstraint(
                condition=Q(quantity__gte=1),
                name="orders_addon_quantity_positive",
            ),
            models.CheckConstraint(
                condition=Q(line_total__gte=0),
                name="orders_addon_total_nonneg",
            ),
        ]

    def __str__(self):
        return f"{self.addon_name_snapshot} x {self.quantity}"
