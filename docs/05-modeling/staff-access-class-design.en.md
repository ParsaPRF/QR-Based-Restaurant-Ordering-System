# Staff Access — Current Implementation and Future Scope

**Reference:** `main@5876477`, 2026-12-22.

## Identity and roles

Customer and staff accounts share the `identity.User` model. Staff and Manager sign-in reuse the OTP flow in `customer_auth`; operational accounts must be provisioned before sign-in.

The `staff_role` field supports four values:

- `CUSTOMER`: default customer role.
- `KITCHEN`: access the kitchen queue and advance item preparation states.
- `SERVICE`: view ready orders and confirm delivery.
- `MANAGER`: access the React management portal and the Kitchen/Service operational APIs.

`GET /api/v1/customer-auth/staff/me/` returns the authenticated account's role; CUSTOMER accounts receive 403. Backend permissions remain authoritative regardless of Frontend navigation:

- `IsKitchenStaff` allows `KITCHEN` and `MANAGER`.
- `IsServiceStaff` allows `SERVICE` and `MANAGER`.
- `IsManager` allows only an active user with the exact `MANAGER` role to access Management APIs.

## Staff provisioning and management

The React portal at `/management/staff` supports listing, creating, updating and deactivating operational staff. The staff-management API provisions only `KITCHEN` and `SERVICE`; it cannot create or promote an account to `MANAGER`. A Manager account must be provisioned through a trusted process.

- `GET, POST /api/v1/management/staff/`
- `GET, PATCH /api/v1/management/staff/{user_id}/`

Changing a staff role or deactivating the account invalidates existing sessions through `token_version`.

Keep these Django fields separate from the operational role:

- `staff_role`: product role used by API permissions.
- `is_staff`: permission to sign in to Django Admin.
- `is_superuser`: full Django Admin privileges.

Kitchen and Service workers do not need Django Admin or superuser privileges for their operational pages.

## Activity and handover records

`OrderActivity` records `ITEM_STATUS_CHANGED`, `ORDER_READY`, and `ORDER_DELIVERED` events with actor, order, optional item, before/after status, and timestamp. The Order model stores `ready_at`, `delivered_at`, and `delivered_by`. Only Service/Manager can confirm delivery of a READY order; Kitchen advances item-preparation states.

## Limitations and future scope

- The current React Management portal includes Dashboard, Catalog, AddOns, Staff, Tables/QR, and Restaurant Settings. The `/management/orders` page and manager order-search API are not implemented.
- Full Ingredient CRUD is not available in the React Management UI; Django Admin remains the current management path.
- `OrderActivity` is order-workflow history, not a standalone Notification/NotificationAttempt system or comprehensive audit coverage for every domain operation.
- Future management domains should receive least-privilege permissions and explicit audit coverage.
