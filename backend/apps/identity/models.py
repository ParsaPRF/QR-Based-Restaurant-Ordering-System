from django.contrib.auth.models import AbstractUser
from django.db import models

from .managers import UserManager
from .validators import phone_number_validator


class User(AbstractUser):
    class StaffRole(models.TextChoices):
        CUSTOMER = "CUSTOMER", "Customer"
        KITCHEN = "KITCHEN", "Kitchen"
        SERVICE = "SERVICE", "Service"
        MANAGER = "MANAGER", "Manager"

    username = None

    phone_number = models.CharField(
        max_length=16,
        unique=True,
        validators=[phone_number_validator],
    )

    staff_role = models.CharField(
        max_length=16,
        choices=StaffRole.choices,
        default=StaffRole.CUSTOMER,
        db_index=True,
    )

    phone_verified_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    # Invalidates previously issued tokens when incremented.
    token_version = models.PositiveIntegerField(default=0)

    USERNAME_FIELD = "phone_number"

    REQUIRED_FIELDS = []

    objects = UserManager()

    def __str__(self):
        return self.phone_number