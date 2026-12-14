from datetime import timedelta

from django.conf import settings
from django.db import transaction
from django.utils import timezone

from apps.tables.models import RestaurantTable, TableSession, digest_token

class InvalidTableSession(Exception):
    pass

class InactiveTableError(Exception):
    pass

@transaction.atomic
def create_table_session(table, customer=None):
    table = RestaurantTable.objects.select_for_update().get(pk=table.pk)

    if not table.is_active:
        raise InactiveTableError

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

    token_digest = digest_token(raw_token)

    session = (
        TableSession.objects
        .select_related("table", "customer")
        .filter(
            token_digest=token_digest,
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


def attach_customer_to_session(raw_token, customer):
    if not isinstance(raw_token, str) or not 32 <= len(raw_token) <= 128:
        raise InvalidTableSession

    token_digest = digest_token(raw_token)
    invalid_session = False
    session = None

    with transaction.atomic():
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

        table = (
            RestaurantTable.objects
            .select_for_update()
            .filter(pk=table_id)
            .first()
        )

        if table is None:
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

        if session is None:
            raise InvalidTableSession

        now = timezone.now()

        if session.expires_at <= now:
            session.status = TableSession.Status.EXPIRED
            session.save(update_fields=["status"])
            invalid_session = True

        elif not table.is_active:
            session.status = TableSession.Status.REVOKED
            session.revoked_at = now
            session.save(update_fields=["status", "revoked_at"])
            invalid_session = True

        elif session.customer_id and session.customer_id != customer.pk:
            raise InvalidTableSession

        else:
            session.customer = customer
            session.last_activity_at = now
            session.save(update_fields=["customer", "last_activity_at"])

    if invalid_session:
        raise InvalidTableSession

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