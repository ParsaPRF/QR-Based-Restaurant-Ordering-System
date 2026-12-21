from django.contrib.auth import get_user_model
from django.db import IntegrityError, transaction
from django.db.models import F


User = get_user_model()
STAFF_ROLES = (User.StaffRole.KITCHEN, User.StaffRole.SERVICE)


class StaffPhoneConflict(Exception):
    """Raised when a phone number already belongs to any account."""


def get_managed_staff_queryset():
    """Limit every staff lookup to operational roles before filtering by ID."""
    return User.objects.filter(staff_role__in=STAFF_ROLES).order_by(
        "first_name",
        "last_name",
        "pk",
    )


def create_staff_account(*, phone_number, first_name, last_name, staff_role):
    """Provision an active, unverified operational account without credentials."""
    try:
        # Keep the insert in a savepoint so a uniqueness race can be handled
        # safely without leaving an outer request transaction marked broken.
        with transaction.atomic():
            return User.objects.create_user(
                phone_number=phone_number,
                first_name=first_name,
                last_name=last_name,
                staff_role=staff_role,
                is_active=True,
                phone_verified_at=None,
                is_staff=False,
                is_superuser=False,
            )
    except IntegrityError as exc:
        # The unique DB constraint is the final authority and also closes
        # the race between concurrent provisioning requests.
        if User.objects.filter(phone_number=phone_number).exists():
            raise StaffPhoneConflict from exc
        raise


@transaction.atomic
def update_staff_account(*, staff_user_id, changes):
    """Apply allowed changes and revoke all old sessions on role/state changes."""
    staff_user = (
        get_managed_staff_queryset()
        .select_for_update()
        .get(pk=staff_user_id)
    )

    security_changed = (
        "staff_role" in changes and changes["staff_role"] != staff_user.staff_role
    ) or (
        "is_active" in changes and changes["is_active"] != staff_user.is_active
    )

    update_values = dict(changes)
    if security_changed:
        update_values["token_version"] = F("token_version") + 1

    User.objects.filter(pk=staff_user.pk).update(**update_values)
    staff_user.refresh_from_db()
    return staff_user
