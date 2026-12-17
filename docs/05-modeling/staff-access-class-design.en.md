# Staff Access — Current Implementation and Future Scope

## Current implementation

Customer and staff accounts share the `identity.User` model. Staff sign-in reuses Customer Auth OTP; there is no public staff registration, and staff accounts must be created through Django Admin.

The `staff_role` field supports four values:

- `CUSTOMER`: default role for customer accounts.
- `KITCHEN`: read the kitchen queue and advance item preparation states.
- `SERVICE`: read ready orders and confirm delivery.
- `MANAGER`: operational access to both Kitchen and Service workflows.

`GET /api/v1/customer-auth/staff/me/` returns the authenticated account's staff role; CUSTOMER accounts receive 403. Server-side API permissions remain authoritative regardless of Frontend navigation: `IsKitchenStaff` allows KITCHEN/MANAGER and `IsServiceStaff` allows SERVICE/MANAGER.

`is_staff` and `is_superuser` remain Django Admin permissions. Do not enable them merely to grant operational staff access. Ordinary Kitchen/Service workers should not receive Django Admin or superuser privileges just to use operational pages.

## Activity and handover records

`OrderActivity` records `ITEM_STATUS_CHANGED`, `ORDER_READY`, and `ORDER_DELIVERED` events with actor, order, optional item, before/after status, and timestamp. The Order model stores `ready_at`, `delivered_at`, and `delivered_by`. Only Service/Manager can confirm delivery of a READY order; Kitchen can only advance item-preparation states.

## Limitations and future scope

- A React management portal and management operations for catalog, tables, restaurant settings, staff administration, and refunds are not part of this MVP; those operations continue through Django Admin.
- The current MANAGER role shares operational Kitchen/Service access. It does not imply a complete management portal or fine-grained management permissions.
- `OrderActivity` is order-workflow history, not a standalone Notification/NotificationAttempt system or comprehensive audit coverage for every domain operation.
- Before adding management operations, define least-privilege boundaries, Catalog/Tables/Settings permissions, and audit reporting for each operation separately.
