
from datetime import time
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import Q
from django.utils import timezone


class RestaurantSettings(models.Model):
    id = models.PositiveSmallIntegerField(
        primary_key=True,
        default=1,
        editable=False,
    )

    # Public restaurant profile
    restaurant_name = models.CharField(max_length=150, blank=True)
    logo = models.ImageField(
        upload_to="restaurant/branding/",
        blank=True,
    )
    tagline = models.CharField(max_length=255, blank=True)
    description = models.TextField(blank=True)
    about_us = models.TextField(blank=True)
    hero_image = models.ImageField(
        upload_to="restaurant/branding/",
        blank=True,
    )
    about_image = models.ImageField(
        upload_to="restaurant/branding/",
        blank=True,
    )

    # Contact information
    address = models.TextField(blank=True)
    phone = models.CharField(max_length=30, blank=True)
    email = models.EmailField(blank=True)
    map_url = models.URLField(max_length=500, blank=True)

    # Operational settings
    opening_time = models.TimeField(default=time(9, 0))
    closing_time = models.TimeField(default=time(23, 0))
    orders_enabled = models.BooleanField(default=False)
    timezone = models.CharField(max_length=64, default="Asia/Tehran")
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Restaurant settings"
        verbose_name_plural = "Restaurant settings"
        constraints = [
            models.CheckConstraint(
                condition=Q(id=1),
                name="restaurant_settings_singleton_pk",
            ),
        ]

    def __str__(self):
        return self.restaurant_name or "Restaurant settings"

    @classmethod
    def get_solo(cls):
        settings, _ = cls.objects.get_or_create(pk=1)
        return settings

    def clean(self):
        super().clean()

        try:
            ZoneInfo(self.timezone)
        except (ZoneInfoNotFoundError, ValueError, TypeError):
            raise ValidationError({
                "timezone": "Enter a valid IANA time zone.",
            })

        if self.opening_time >= self.closing_time:
            raise ValidationError({
                "closing_time": (
                    "Closing time must be later than opening time. "
                    "Overnight schedules are not supported in the MVP."
                ),
            })

    def save(self, *args, **kwargs):
        if self.pk not in (None, 1):
            raise ValidationError("Only one RestaurantSettings record is allowed.")
        self.pk = 1
        self.full_clean()
        return super().save(*args, **kwargs)

    def is_within_business_hours(self, now=None):
        current = now or timezone.now()
        zone = ZoneInfo(self.timezone)

        if timezone.is_naive(current):
            current = timezone.make_aware(current, zone)

        local_time = current.astimezone(zone).time().replace(tzinfo=None)
        return self.opening_time <= local_time < self.closing_time

    def can_accept_new_orders(self, now=None):
        return self.orders_enabled and self.is_within_business_hours(now)
