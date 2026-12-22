> **Historical/current status:** The decision text below records the original proposal when the management pages were placeholders. It was subsequently implemented in `main@5876477` for Dashboard, Catalog, AddOns, Staff, Tables/QR, and Settings. Orders and Cancellation/Refund remain outside the current runtime. See the [current management panel design](../06-system-design/management-panel-design.en.md).

# ADR-0009: React Management Portal and Backend Boundary

- **Status:** Accepted as target architecture; not implemented
- **Date:** 2026-12-20

## Context

The React route `/management` and the corresponding `frontend/src/features/management/` feature already exist, but their pages are placeholders. Catalog, table, staff-account, and restaurant-setting administration is currently handled mainly through Django Admin. The operational `MANAGER` role already exists on `identity.User.staff_role`, and customers and staff share the existing OTP/JWT flow.

The goal is to turn the existing React route into a dedicated restaurant-management interface. This is not a new website, a separate authentication system, or another technical replacement for Django Admin.

## Options

1. Move all management behavior and CRUD into one central Django app.
2. Add management APIs to the owning Domains without a dedicated management app.
3. Add a central `management` app for the Dashboard and cross-domain management aggregation, while keeping each Domain's APIs and logic in its owning app.

## Decision

Option 3 is selected:

1. The manager UI remains the existing React feature at `/management`.
2. A Django app named `management`, proposed at `backend/apps/management/`, will provide the Dashboard and genuinely cross-domain management capabilities.
3. The `management` app will not own Catalog, Tables, Identity, Orders, or Restaurant Settings models or CRUD.
4. Write-capable management APIs remain in their owning Domains; proposed packages are `catalog/management_api/`, `tables/management_api/`, `identity/management_api/`, `orders/management_api/`, and `restaurant_settings/management_api/`.
5. These Domain URLs are composed under the unified `/api/v1/management/` namespace through `management/urls.py`. URL aggregation does not transfer logic ownership.
6. Manager sign-in reuses the existing OTP/JWT flow. The manager account must already have been created by a Superuser or trusted provisioning process, be active, and have `staff_role=MANAGER`. After sign-in, the frontend reads the existing `GET /api/v1/customer-auth/staff/me/` profile and accepts only the exact `MANAGER` role. OTP verification alone never grants manager privileges; an unknown number or account with another role is never promoted to Manager by the sign-in flow.
7. Every management endpoint, including read-only endpoints, enforces the `MANAGER` permission on the backend; a frontend route guard is only a user-experience control.
8. The initial Dashboard is a computed read model/DTO and does not require a new table or migration.
9. Django Admin is retained as a technical/support tool; the React portal becomes the manager's day-to-day interface.
10. The Staff page allows an operational manager to view and manage only `KITCHEN` and `SERVICE` accounts. `CUSTOMER` and `MANAGER` accounts are outside this page's scope; a manager cannot change their own role or another manager's role, or grant Django Admin privileges.
11. The Orders page is read-only in the first version. Order-state changes continue through the existing Kitchen and Service workflows and the APIs owned by the `orders` Domain.
12. Table QR and access-code operations must protect secrets: a raw access code is shown only when created or reset, and only its hash is stored. The raw QR token, or an image containing it, is exposed to the authorized user only when generated or rotated; rotation invalidates the previous token. Neither value may be written to logs or retrieved again through later API calls.

## Responsibility Boundaries

| Area | Owner |
|---|---|
| Dashboard and cross-domain metrics | `management` |
| Foods, categories, ingredients, and add-ons | `catalog` |
| Tables, access codes, sessions, and QR | `tables` |
| User accounts, roles, and permissions | `identity` |
| Orders, statuses, and operational history | `orders` |
| Operating hours and restaurant profile | `restaurant_settings` |
| Payment and provider interaction | `payments` |

## Authentication and Security

- A manager is an existing `identity.User` with `staff_role=MANAGER`; no separate User or authentication table is introduced. Creating or promoting an account to `MANAGER` is restricted to a Superuser or trusted provisioning process.
- The current OTP flow may create a CUSTOMER account for an unknown phone number; that behavior must never be treated as manager provisioning. A profile with any role other than `MANAGER`, or an inactive account, is denied access to the portal and all management APIs.
- `staff_role=MANAGER` is not equivalent to `is_staff=True` or `is_superuser=True`. Django Admin access must not be inferred from the operational role.
- Management authorization is enforced by the backend on every endpoint; frontend controls do not replace backend authorization.
- An operational manager can view and manage only `KITCHEN` and `SERVICE` accounts. Viewing or changing `CUSTOMER` and `MANAGER` accounts, changing their own role or another manager's role, and granting `is_staff`, `is_superuser`, or Django permissions are outside this workflow.
- Table access codes are stored as hashes, and the raw value cannot be retrieved after its one-time display. QR tokens are stored as digests; rotation must invalidate the previous token. Raw codes, raw tokens, and login-capable data must not appear in logs, error messages, or later responses.
- Table deactivation must go through the owning `tables` Domain so the existing active-TableSession revocation behavior is preserved. Resetting an access code, rotating QR, and deactivating a table are sensitive operations and require explicit user confirmation.
- Mutations must use the validation and services of the owning Domain; management endpoints must not bypass model constraints.

## Initial Dashboard Design

- `today_order_count`: orders created on the current restaurant-local date, based on `created_at` and `RestaurantSettings.timezone`; pending-payment orders are included.
- `pending_payment_count`: orders whose status is `PENDING_PAYMENT` at response-generation time.
- `queued_count`, `in_preparation_count`, and `ready_count`: current orders in the corresponding states at response-generation time; these counters are not limited to orders created today.
- `completed_today_count`: orders whose `delivered_at` falls on the current restaurant-local date.
- `active_menu_item_count`: menu items available for sale/display with `is_available=True` and an active Category.
- `active_table_count`: tables with `is_active=True`.
- Order-intake state, opening/closing times, and timezone are read from `RestaurantSettings`.

All current-state counters are snapshots taken when the response is generated. The first release will not label an amount as “revenue.” Until Refund policy, financial reconciliation, and reporting definitions are settled, operational order counts and payment status must remain distinct from financial reporting.

## Consequences

- The `management` app stays small and focused rather than becoming a God App.
- Domains continue to own their data and business rules.
- Management routes have one API namespace while implementation remains distributed by Domain.
- The Dashboard may need read-only queries across several apps; those dependencies must remain one-way, limited, and contained in the Management service layer.
- No Dashboard model or migration is initially required.
- The first-version Orders page is read-only and does not duplicate Kitchen/Service operations.
- Proposed paths are not usable API endpoints until implemented.

## Related Documents

- [Management Panel Design](../06-system-design/management-panel-design.en.md)
- [Management Class Design](../05-modeling/management-class-design.en.md)
- [API Outline](../06-system-design/api-outline.en.md)
- [Backend Module Decomposition](../04-architecture/module-decomposition.en.md)
