from dataclasses import dataclass
from datetime import date, datetime, time, timedelta
from zoneinfo import ZoneInfo

from django.db.models import Count, Q
from django.utils import timezone

from apps.catalog.models import MenuItem
from apps.orders.models import Order
from apps.restaurant_settings.models import RestaurantSettings
from apps.tables.models import RestaurantTable


@dataclass(frozen=True)
class DashboardSummary:
    business_date: date
    generated_at: datetime
    today_order_count: int
    pending_payment_count: int
    queued_count: int
    in_preparation_count: int
    ready_count: int
    completed_today_count: int
    active_menu_item_count: int
    active_table_count: int
    orders_enabled: bool
    opening_time: time
    closing_time: time
    timezone: str


class ManagementDashboardService:
    """Build a read-only dashboard snapshot from the owning domain models."""

    @classmethod
    def build_summary(cls, now=None):
        restaurant = RestaurantSettings.get_solo()
        restaurant_zone = ZoneInfo(restaurant.timezone)

        generated_at = now or timezone.now()
        if timezone.is_naive(generated_at):
            generated_at = timezone.make_aware(generated_at, restaurant_zone)

        local_now = generated_at.astimezone(restaurant_zone)
        business_date = local_now.date()

        # Use local-midnight boundaries instead of created_at__date so the
        # business day follows RestaurantSettings.timezone, not DB timezone.
        day_start = datetime.combine(
            business_date,
            time.min,
            tzinfo=restaurant_zone,
        )
        next_day_start = datetime.combine(
            business_date + timedelta(days=1),
            time.min,
            tzinfo=restaurant_zone,
        )

        order_counts = Order.objects.aggregate(
            today_order_count=Count(
                "pk",
                filter=Q(
                    created_at__gte=day_start,
                    created_at__lt=next_day_start,
                ),
            ),
            pending_payment_count=Count(
                "pk",
                filter=Q(status=Order.Status.PENDING_PAYMENT),
            ),
            queued_count=Count(
                "pk",
                filter=Q(status=Order.Status.QUEUED),
            ),
            in_preparation_count=Count(
                "pk",
                filter=Q(status=Order.Status.IN_PREPARATION),
            ),
            ready_count=Count(
                "pk",
                filter=Q(status=Order.Status.READY),
            ),
            completed_today_count=Count(
                "pk",
                filter=Q(
                    delivered_at__gte=day_start,
                    delivered_at__lt=next_day_start,
                ),
            ),
        )

        return DashboardSummary(
            business_date=business_date,
            generated_at=generated_at,
            today_order_count=order_counts["today_order_count"],
            pending_payment_count=order_counts["pending_payment_count"],
            queued_count=order_counts["queued_count"],
            in_preparation_count=order_counts["in_preparation_count"],
            ready_count=order_counts["ready_count"],
            completed_today_count=order_counts["completed_today_count"],
            active_menu_item_count=MenuItem.objects.filter(
                is_available=True,
                category__is_active=True,
            ).count(),
            active_table_count=RestaurantTable.objects.filter(
                is_active=True,
            ).count(),
            orders_enabled=restaurant.orders_enabled,
            opening_time=restaurant.opening_time,
            closing_time=restaurant.closing_time,
            timezone=restaurant.timezone,
        )
