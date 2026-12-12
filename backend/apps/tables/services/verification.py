from django.db import transaction

from apps.tables.models import RestaurantTable

from .rate_limiter import (
    check_access_code_rate_limit,
    record_failed_access_attempt,
)


class InvalidTableCredentials(Exception):
    pass


class TableUnavailable(Exception):
    pass


class TableAccessRateLimited(Exception):
    def __init__(self, retry_after):
        self.retry_after = retry_after
        super().__init__("Too many access attempts.")


def verify_manual_table_access(
    table_number,
    access_code,
    client_ip,
):
    table_number = table_number.strip()

    decision = check_access_code_rate_limit(
        table_number,
        client_ip,
    )

    if not decision.allowed:
        raise TableAccessRateLimited(decision.retry_after)

    with transaction.atomic():
        table = (
            RestaurantTable.objects
            .select_for_update()
            .filter(table_number=table_number)
            .first()
        )

        if table is None:
            record_failed_access_attempt(
                table_number,
                client_ip,
            )
            raise InvalidTableCredentials

        if not table.is_active:
            raise TableUnavailable

        if not table.check_access_code(access_code):
            record_failed_access_attempt(
                table_number,
                client_ip,
            )
            raise InvalidTableCredentials

        return table


def resolve_qr_table(token):
    from apps.tables.models import digest_token

    if not isinstance(token, str) or not 32 <= len(token) <= 128:
        raise InvalidTableCredentials

    table = (
        RestaurantTable.objects
        .filter(qr_token_digest=digest_token(token))
        .first()
    )

    if table is None:
        raise InvalidTableCredentials

    if not table.is_active:
        raise TableUnavailable

    return table