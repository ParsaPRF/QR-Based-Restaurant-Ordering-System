import base64
from io import BytesIO

import qrcode

from django.conf import settings
from django.db import IntegrityError, transaction
from django.utils import timezone

from apps.tables.models import RestaurantTable, TableSession


class TableNumberConflict(Exception):
    pass


def _build_qr_payload(raw_token):
    frontend_url = settings.FRONTEND_BASE_URL.rstrip("/")
    qr_url = f"{frontend_url}/q/{raw_token}"

    qr = qrcode.QRCode(
        version=None,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=10,
        border=4,
    )
    qr.add_data(qr_url)
    qr.make(fit=True)

    image = qr.make_image(fill_color="black", back_color="white")
    buffer = BytesIO()
    image.save(buffer, format="PNG")
    encoded = base64.b64encode(buffer.getvalue()).decode("ascii")

    return {
        "qr_url": qr_url,
        "qr_code_data_url": f"data:image/png;base64,{encoded}",
    }


def management_table_queryset():
    from django.db.models import Count, Q

    now = timezone.now()
    return (
        RestaurantTable.objects.annotate(
            active_sessions_count=Count(
                "sessions",
                filter=Q(
                    sessions__status=TableSession.Status.ACTIVE,
                    sessions__expires_at__gt=now,
                ),
                distinct=True,
            )
        )
        .order_by("table_number", "pk")
    )


def get_management_table(table_id):
    return management_table_queryset().get(pk=table_id)


@transaction.atomic
def create_management_table(*, table_number, access_code):
    try:
        # A savepoint turns a concurrent unique-key collision into a
        # controlled API conflict without breaking the outer transaction.
        with transaction.atomic():
            table = RestaurantTable.objects.create(table_number=table_number)
    except IntegrityError as exc:
        raise TableNumberConflict from exc

    table.set_access_code(access_code)
    raw_qr_token = table.rotate_qr_token()
    payload = _build_qr_payload(raw_qr_token)
    return get_management_table(table.pk), access_code, payload


@transaction.atomic
def update_management_table(table, *, table_number):
    locked = RestaurantTable.objects.select_for_update().get(pk=table.pk)
    if locked.table_number != table_number:
        locked.table_number = table_number
        try:
            with transaction.atomic():
                locked.save(update_fields=["table_number", "updated_at"])
        except IntegrityError as exc:
            raise TableNumberConflict from exc
    return get_management_table(locked.pk)


@transaction.atomic
def reset_management_table_access_code(table, access_code):
    locked = RestaurantTable.objects.select_for_update().get(pk=table.pk)
    locked.set_access_code(access_code)
    return get_management_table(locked.pk), access_code


@transaction.atomic
def rotate_management_table_qr(table):
    locked = RestaurantTable.objects.select_for_update().get(pk=table.pk)
    raw_qr_token = locked.rotate_qr_token()
    return get_management_table(locked.pk), _build_qr_payload(raw_qr_token)


@transaction.atomic
def revoke_management_table_qr(table):
    locked = RestaurantTable.objects.select_for_update().get(pk=table.pk)
    locked.revoke_qr_token()
    return get_management_table(locked.pk)


@transaction.atomic
def revoke_all_management_table_qrs():
    revoked_at = timezone.now()
    revoked_count = RestaurantTable.objects.filter(
        qr_token_digest__isnull=False,
    ).update(
        qr_token_digest=None,
        qr_token_expires_at=None,
        updated_at=revoked_at,
    )
    return revoked_count, revoked_at


@transaction.atomic
def set_management_table_active(table, *, is_active):
    locked = RestaurantTable.objects.select_for_update().get(pk=table.pk)

    if is_active and not locked.is_active:
        locked.activate()
    elif not is_active and locked.is_active:
        # This Domain method also revokes all active sessions for the table.
        locked.deactivate()

    return get_management_table(locked.pk)
