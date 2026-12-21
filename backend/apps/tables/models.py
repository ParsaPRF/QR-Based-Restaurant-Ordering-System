import hashlib
import secrets
import uuid
from datetime import timedelta


from django.conf import settings
from django.contrib.auth.hashers import check_password, make_password
from django.core.exceptions import ValidationError
from django.db import models, transaction
from django.utils import timezone


def digest_token(token):
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


class RestaurantTable(models.Model):
    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    table_number = models.CharField(
        max_length=32,
        unique=True,
    )

    qr_token_digest = models.CharField(
        max_length=64,
        unique=True,
        null=True,
        blank=True,
    )

    qr_token_expires_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    access_code_hash = models.CharField(
        max_length=128,
        blank=True,
    )

    is_active = models.BooleanField(default=True)

    deactivated_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["table_number"]
        verbose_name = "Restaurant Table"
        verbose_name_plural = "Restaurant Tables"

    def __str__(self):
        return f"Table {self.table_number}"

    @property
    def has_valid_qr_token(self):
        return bool(
            self.qr_token_digest
            and self.qr_token_expires_at
            and self.qr_token_expires_at > timezone.now()
        )

    def rotate_qr_token(self):
        if not self.pk:
            raise ValueError("Save the table before generating its QR token.")

        raw_token = secrets.token_urlsafe(32)

        # Only the digest and its expiry are stored; the raw token is returned once.
        self.qr_token_digest = digest_token(raw_token)
        self.qr_token_expires_at = timezone.now() + timedelta(
            seconds=settings.TABLE_QR_TOKEN_TTL_SECONDS
        )
        self.save(
            update_fields=[
                "qr_token_digest",
                "qr_token_expires_at",
                "updated_at",
            ]
        )

        return raw_token

    def revoke_qr_token(self):
        if self.qr_token_digest is None and self.qr_token_expires_at is None:
            return

        self.qr_token_digest = None
        self.qr_token_expires_at = None
        self.save(
            update_fields=[
                "qr_token_digest",
                "qr_token_expires_at",
                "updated_at",
            ]
        )

    def matches_qr_token(self, token):
        if not isinstance(token, str) or not self.has_valid_qr_token:
            return False

        return secrets.compare_digest(
            self.qr_token_digest,
            digest_token(token),
        )

    def set_access_code(self, code):
        if not code.isdigit() or len(code) != 6:
            raise ValidationError(
                "Access code must contain exactly 6 digits."
            )

        self.access_code_hash = make_password(code)
        self.save(update_fields=["access_code_hash", "updated_at"])

    def check_access_code(self, code):
        if not self.access_code_hash:
            return False

        return check_password(code, self.access_code_hash)


    @transaction.atomic
    def deactivate(self):
        now = timezone.now()

        self.is_active = False
        self.deactivated_at = now

        self.save(
            update_fields=[
                "is_active",
                "deactivated_at",
                "updated_at",
            ]
        )

        # Revoke active sessions when a table is deactivated.
        self.sessions.filter(
            status=TableSession.Status.ACTIVE,
        ).update(
            status=TableSession.Status.REVOKED,
            revoked_at=now,
        )

    def activate(self):
        self.is_active = True
        self.deactivated_at = None

        self.save(
            update_fields=[
                "is_active",
                "deactivated_at",
                "updated_at",
            ]
        )


class TableSession(models.Model):

    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Active"
        EXPIRED = "EXPIRED", "Expired"
        REVOKED = "REVOKED", "Revoked"

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    table = models.ForeignKey(
        RestaurantTable,
        on_delete=models.PROTECT,
        related_name="sessions",
    )

    customer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="table_sessions",
    )

    token_digest = models.CharField(
        max_length=64,
        unique=True,
    )

    status = models.CharField(
        max_length=10,
        choices=Status.choices,
        default=Status.ACTIVE,
    )

    created_at = models.DateTimeField(auto_now_add=True)

    last_activity_at = models.DateTimeField(
        default=timezone.now,
    )

    expires_at = models.DateTimeField()

    revoked_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Table Session"
        verbose_name_plural = "Table Sessions"

        indexes = [
            models.Index(
                fields=["table", "status", "expires_at"],
                name="tables_session_table_idx",
            ),
            models.Index(
                fields=["customer", "status"],
                name="tables_session_customer_idx",
            ),
        ]

    def __str__(self):
        return f"{self.table} - {self.status}"

    @staticmethod
    def generate_token():
        raw_token = secrets.token_urlsafe(32)
        return raw_token, digest_token(raw_token)

    @property
    def is_valid(self):
        return (
            self.status == self.Status.ACTIVE
            and self.expires_at > timezone.now()
        )

    @property
    def can_place_orders(self):
        return self.is_valid and self.table.is_active

    def revoke(self):
        self.status = self.Status.REVOKED
        self.revoked_at = timezone.now()
        self.save(update_fields=["status", "revoked_at"])