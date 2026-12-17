# Staff Access — Current State and Future Design

## Current implementation

There is no `staff_access` Django app, `StaffUser`, custom `Role`, or role-to-permission model. Staff accounts are rows in the shared `identity.User` table. Staff OTP login reuses Customer Auth. Kitchen APIs use Django REST Framework `IsAdminUser`, which checks `is_staff`.

`is_superuser` is broader Django administrative authority and should not be granted merely to provide kitchen access.

## Current limitations

- Any `is_staff=True` user can access kitchen list/status/completion APIs.
- No separate `KITCHEN_STAFF` and `MANAGER` roles are enforced by the application.
- No dedicated permission checks for catalog, tables, restaurant settings, cancellation review, or refund.
- Order/OrderItem status changes do not currently persist a separate `changed_by` audit-history model.

## Future design direction

Prefer Django Groups/Permissions initially. Introduce a custom Role model only if permissions cannot be expressed cleanly with Django's authorization framework. Define least-privilege permission codes and actor audit records before opening management operations to staff accounts.
