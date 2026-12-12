from datetime import timedelta

from django.conf import settings
from django.db import transaction
from django.utils import timezone

from apps.tables.models import (
    RestaurantTable,
    TableSession,
)


class InvalidTableSession(Exception):
    pass


def create_table_session(table, customer=None):
    if not table.is_active:
        raise ValueError("Cannot create a session for an inactive table.")

    ttl = settings.TABLE_SESSION_TTL_SECONDS

    if ttl <= 0:
        raise ValueError("Table session TTL must be positive.")

    raw_token, token_digest = TableSession.generate_token()
    now = timezone.now()

    session = TableSession.objects.create(
        table=table,
        customer=customer,
        token_digest=token_digest,
        expires_at=now + timedelta(seconds=ttl),
        last_activity_at=now,
    )

    return session, raw_token


def get_valid_table_session(raw_token):
    if not isinstance(raw_token, str) or not 32 <= len(raw_token) <= 128:
        return None

    from apps.tables.models import digest_token

    session = (
        TableSession.objects
        .select_related("table", "customer")
        .filter(
            token_digest=digest_token(raw_token),
            status=TableSession.Status.ACTIVE,
        )
        .first()
    )

    if session is None:
        return None

    now = timezone.now()

    if session.expires_at <= now:
        TableSession.objects.filter(
            pk=session.pk,
            status=TableSession.Status.ACTIVE,
        ).update(status=TableSession.Status.EXPIRED)

        return None

    if not session.table.is_active:
        TableSession.objects.filter(
            pk=session.pk,
            status=TableSession.Status.ACTIVE,
        ).update(
            status=TableSession.Status.REVOKED,
            revoked_at=now,
        )

        return None

    return session


@transaction.atomic
def attach_customer_to_session(raw_token, customer):
    session = get_valid_table_session(raw_token)

    if session is None:
        raise InvalidTableSession

    session = TableSession.objects.select_for_update().get(
        pk=session.pk,
    )

    if session.customer_id and session.customer_id != customer.pk:
        raise InvalidTableSession

    session.customer = customer
    session.save(update_fields=["customer"])

    return session


def revoke_table_session(raw_token):
    session = get_valid_table_session(raw_token)

    if session is None:
        return False

    session.revoke()
    return True


def revoke_table_sessions(table):
    now = timezone.now()

    return TableSession.objects.filter(
        table=table,
        status=TableSession.Status.ACTIVE,
    ).update(
        status=TableSession.Status.REVOKED,
        revoked_at=now,
    )