import hashlib
import json
from decimal import Decimal

from django.db import IntegrityError, transaction
from django.utils import timezone

from rest_framework.exceptions import PermissionDenied, ValidationError

from apps.catalog.models import MenuItem, MenuItemAddon
from apps.orders.models import Order, OrderItem, OrderItemAddon
from apps.payments.models import Payment
from apps.restaurant_settings.models import RestaurantSettings
from apps.tables.models import RestaurantTable, TableSession, digest_token
from apps.tables.services.sessions import InvalidTableSession


MAX_TOMAN_AMOUNT = Decimal("999999999999999")


class IdempotencyConflict(Exception):
    pass


class OrderingClosed(Exception):
    pass


def _build_checkout_fingerprint(*, token_digest, items_data, customer_note):
    normalized_items = []
    for item in items_data:
        addons = [
            {
                "addon_id": int(addon["addon_id"]),
                "quantity": int(addon["quantity"]),
            }
            for addon in item.get("addons", [])
        ]
        addons.sort(key=lambda addon: addon["addon_id"])
        normalized_items.append({
            "menu_item_id": int(item["menu_item_id"]),
            "quantity": int(item["quantity"]),
            "addons": addons,
        })

    payload = {
        "table_session": token_digest,
        "items": normalized_items,
        "customer_note": customer_note or "",
    }
    serialized = json.dumps(
        payload,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    )
    return hashlib.sha256(serialized.encode("utf-8")).hexdigest()


def _load_idempotent_order(*, customer, idempotency_key, fingerprint):
    order = Order.objects.filter(
        customer=customer,
        idempotency_key=idempotency_key,
    ).first()
    if order is None:
        return None

    if order.checkout_fingerprint != fingerprint:
        raise IdempotencyConflict

    payment = Payment.objects.get(order=order)
    return order, payment, False


def create_order_from_checkout(
    *,
    customer,
    raw_table_session_token,
    idempotency_key,
    items_data,
    customer_note="",
):
    if (
        not isinstance(idempotency_key, str)
        or not idempotency_key.strip()
        or len(idempotency_key) > 128
    ):
        raise ValidationError({
            "idempotency_key": "A valid Idempotency-Key header is required."
        })

    if (
        not isinstance(raw_table_session_token, str)
        or not 32 <= len(raw_table_session_token) <= 128
    ):
        raise InvalidTableSession

    token_digest = digest_token(raw_table_session_token)
    fingerprint = _build_checkout_fingerprint(
        token_digest=token_digest,
        items_data=items_data,
        customer_note=customer_note,
    )

    try:
        return _create_order_once(
            customer=customer,
            token_digest=token_digest,
            idempotency_key=idempotency_key,
            fingerprint=fingerprint,
            items_data=items_data,
            customer_note=customer_note,
        )
    except IntegrityError:
        replay = _load_idempotent_order(
            customer=customer,
            idempotency_key=idempotency_key,
            fingerprint=fingerprint,
        )
        if replay is None:
            raise
        return replay


def _create_order_once(
    *,
    customer,
    token_digest,
    idempotency_key,
    fingerprint,
    items_data,
    customer_note,
):
    with transaction.atomic():
        existing = _load_idempotent_order(
            customer=customer,
            idempotency_key=idempotency_key,
            fingerprint=fingerprint,
        )
        if existing is not None:
            return existing

        restaurant_settings = RestaurantSettings.get_solo()
        if not restaurant_settings.can_accept_new_orders():
            raise OrderingClosed

        table_id = (
            TableSession.objects
            .filter(
                token_digest=token_digest,
                status=TableSession.Status.ACTIVE,
            )
            .values_list("table_id", flat=True)
            .first()
        )

        if table_id is None:
            raise InvalidTableSession

        # Lock the table before the session, matching table deactivation order.
        table = (
            RestaurantTable.objects
            .select_for_update()
            .filter(pk=table_id)
            .first()
        )

        if table is None or not table.is_active:
            raise InvalidTableSession

        session = (
            TableSession.objects
            .select_for_update()
            .filter(
                token_digest=token_digest,
                table_id=table.pk,
                status=TableSession.Status.ACTIVE,
            )
            .first()
        )

        if session is None or session.expires_at <= timezone.now():
            raise InvalidTableSession

        if session.customer_id != customer.pk:
            raise PermissionDenied(
                "The active table session is not attached to this customer."
            )

        prepared_items = []
        subtotal = Decimal("0")

        for item_index, submitted_item in enumerate(items_data):
            menu_item = (
                MenuItem.objects
                .select_for_update()
                .select_related("category")
                .filter(pk=submitted_item["menu_item_id"])
                .first()
            )

            if (
                menu_item is None
                or not menu_item.is_available
                or not menu_item.category.is_active
            ):
                raise ValidationError({
                    "items": (
                        f"Item at position {item_index + 1} is unavailable."
                    )
                })

            quantity = submitted_item["quantity"]
            food_line_total = menu_item.price * quantity
            prepared_addons = []
            item_total = food_line_total

            for submitted_addon in submitted_item.get("addons", []):
                menu_item_addon = (
                    MenuItemAddon.objects
                    .select_for_update()
                    .select_related("addon")
                    .filter(
                        menu_item=menu_item,
                        addon_id=submitted_addon["addon_id"],
                        is_available=True,
                        addon__is_active=True,
                    )
                    .first()
                )

                if menu_item_addon is None:
                    raise ValidationError({
                        "items": (
                            f"An add-on for item at position "
                            f"{item_index + 1} is unavailable."
                        )
                    })

                total_addon_quantity = (
                    submitted_addon["quantity"] * quantity
                )
                addon_line_total = (
                    menu_item_addon.price * total_addon_quantity
                )

                prepared_addons.append({
                    "menu_item_addon": menu_item_addon,
                    "name": menu_item_addon.addon.name,
                    "unit_price": menu_item_addon.price,
                    "quantity": total_addon_quantity,
                    "line_total": addon_line_total,
                })
                item_total += addon_line_total

            prepared_items.append({
                "menu_item": menu_item,
                "name": menu_item.name,
                "unit_price": menu_item.price,
                "quantity": quantity,
                "food_line_total": food_line_total,
                "addons": prepared_addons,
            })
            subtotal += item_total

        if subtotal > MAX_TOMAN_AMOUNT:
            raise ValidationError({
                "items": "The order total exceeds the supported Toman amount."
            })

        order = Order.objects.create(
            customer=customer,
            table=table,
            table_session=session,
            idempotency_key=idempotency_key,
            checkout_fingerprint=fingerprint,
            status=Order.Status.PENDING_PAYMENT,
            subtotal=subtotal,
            total=subtotal,
            customer_note=customer_note,
        )

        for prepared_item in prepared_items:
            order_item = OrderItem.objects.create(
                order=order,
                menu_item=prepared_item["menu_item"],
                food_name_snapshot=prepared_item["name"],
                unit_price_snapshot=prepared_item["unit_price"],
                quantity=prepared_item["quantity"],
                line_total=prepared_item["food_line_total"],
            )

            for prepared_addon in prepared_item["addons"]:
                OrderItemAddon.objects.create(
                    order_item=order_item,
                    menu_item_addon=prepared_addon["menu_item_addon"],
                    addon_name_snapshot=prepared_addon["name"],
                    unit_price_snapshot=prepared_addon["unit_price"],
                    quantity=prepared_addon["quantity"],
                    line_total=prepared_addon["line_total"],
                )

        payment = Payment.objects.create(
            order=order,
            amount=order.total,
            currency=order.currency,
            status=Payment.Status.PENDING,
        )

    return order, payment, True
