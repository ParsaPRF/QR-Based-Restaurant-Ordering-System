# React Management Panel Design

**Implementation status (2026-12-22):** The manager login/guard, dashboard, catalog, tables, staff, and settings pages and their current manager APIs are implemented on `feature/management-implementation`. Orders remains a placeholder. This document distinguishes implemented behavior from remaining target scope.

## Product Goal

The manager portal is the React interface at `/management`. Restaurant managers use a Persian, RTL, responsive interface for supported day-to-day operations. Django Admin remains available for technical support, superuser-level operations, and domain configuration not yet exposed by the Management APIs.

## Navigation and page status

| Frontend path | Page | Current status and responsibility |
|---|---|---|
| `/management/login` | Manager sign-in | Implemented; existing OTP flow and staff-profile check |
| `/management` | Dashboard | Implemented; read-only operational counts and restaurant state |
| `/management/catalog` | Catalog management | Implemented for categories and menu items; ingredient/add-on administration not fully exposed here |
| `/management/tables` | Table management | Implemented; table CRUD scope, activation, access-code reset, QR create/rotate/revoke, global QR revocation |
| `/management/staff` | Staff management | Implemented for `KITCHEN` and `SERVICE` accounts only |
| `/management/orders` | Order management | Placeholder; manager order-search API is not registered |
| `/management/settings` | Restaurant settings | Implemented; edit brand profile, images, contact details, operating hours, timezone, and order-intake state |

The implemented frontend page modules include `ManagementCatalogPage.jsx`, `ManagementStaffPage.jsx`, `ManagementTablesPage.jsx`, and `ManagementSettingsPage.jsx` under `frontend/src/features/management/pages/`, with corresponding service modules and layouts. Dashboard and login components are also part of the feature. Orders remains the currently scoped placeholder page.

## Sign-in and Access Control

1. The manager account must be provisioned in advance by a Superuser or trusted provisioning process, be active, and have `staff_role=MANAGER`.
2. The manager enters the existing OTP flow at `/management/login`; the existing OTP request/verify services are reused.
3. After receiving an Access JWT, the frontend reads `GET /api/v1/customer-auth/staff/me/`.
4. Only `staff_role === 'MANAGER'` may enter the Management Layout. `CUSTOMER`, `KITCHEN`, `SERVICE`, and inactive accounts are rejected. OTP verification alone does not create manager privileges.
5. On reload, the profile is recovered through the existing Refresh Cookie mechanism.
6. Every management API request, including read-only requests, enforces `MANAGER` authorization on the backend through `IsManager`; a frontend route guard is not a security boundary.
7. `MANAGER` does not mean `is_staff` or `is_superuser`.

## Pages and Backend Ownership

| Page | Runtime API | Owning Domain | Implemented scope |
|---|---|---|---|
| Dashboard | `GET /api/v1/management/dashboard/` | `management` | Read-only aggregation |
| Catalog | `/api/v1/management/catalog/categories/` and `/items/` | `catalog` | Category and menu-item list/create/detail/partial update; advanced ingredient/add-on management remains in Django Admin |
| Tables | `/api/v1/management/tables/` | `tables` | Table list/create/detail/update, activation, access-code reset, QR issuance, rotation and revocation |
| Staff | `/api/v1/management/staff/` | `identity` | `KITCHEN` and `SERVICE` account list/create/detail/update |
| Settings | `GET, PATCH /api/v1/management/settings/` | `restaurant_settings` | Read/update the singleton settings record; multipart image upload and clear flags |
| Orders | No manager endpoint registered | `orders` | Future search/review page; not available yet |

The API namespace is unified; this does not move all Views and Models into the `management` app. Only the dashboard view belongs to `management`; catalog, tables, staff, and restaurant-settings logic remain in their owning Domains and are composed by `management/urls.py`.

### Restaurant Settings

The `/management/settings` page uses an API owned by the `restaurant_settings` domain. A manager can edit the brand profile, logo, hero/about images, contact details, address, map link, operating hours, timezone, and order-intake switch. The backend validates the IANA timezone and requires `opening_time < closing_time`; overnight schedules are not supported in the MVP. `currently_accepting_orders` is read-only. Checkout accepts new orders only when `orders_enabled` is true and the current restaurant-local time is within the configured operating window.

Images are uploaded through `multipart/form-data`; image URLs are read-only response fields. To remove an image, send the matching `clear_logo`, `clear_hero_image`, or `clear_about_image` flag as true. The existing public restaurant-info API remains read-only and public-only.

## Staff Management Scope

- An operational manager can view and manage only accounts with the `KITCHEN` or `SERVICE` role. The manager may create, edit, or deactivate these accounts.
- `CUSTOMER` and `MANAGER` accounts are not listed, and Staff endpoints do not allow them to be read or changed through this workflow.
- The only assignable roles are `KITCHEN` and `SERVICE`. Promoting an account to `MANAGER`, changing the current manager's role, editing the manager's own account, or granting `is_staff`, `is_superuser`, or Django permissions is forbidden.
- The backend checks phone uniqueness across all `identity.User` records. An existing number returns `409 Conflict`; customer accounts are never converted into staff.
- Staff must be provisioned before their first OTP request. The provisioned account starts with `phone_verified_at=null` and completes phone verification through the existing OTP flow.
- Role and active-state changes increment the user's token version, invalidating previously issued sessions. Staff are deactivated rather than physically deleted.

## Table, Access-Code, and QR Security

- A table access code is shown in raw form only once, when a table is created or its access code is reset. The backend stores only its hash.
- A QR token is generated with `secrets.token_urlsafe(32)`. The database stores its SHA-256 digest and expiry timestamp, not the raw token. The QR URL/image is returned only by table creation or QR rotation.
- Default QR lifetime is 30 days, configured by `TABLE_QR_TOKEN_TTL_SECONDS` (2592000 seconds; must be positive). The lifetime is independent of `TABLE_SESSION_TTL_SECONDS` (4 hours by default).
- QR resolution checks the digest and expiry on the server and rejects expired/revoked tokens. It also rejects a QR for a deactivated table.
- Changing the environment TTL affects newly issued/rotated tokens only. Migration `tables.0002_restauranttable_qr_token_expires_at` assigns an expiry to previously issued QR tokens when it runs; later environment changes do not rewrite stored expiry values.
- QR rotation invalidates the previous QR immediately. Single-table and global QR revocation clear the QR digest and expiry but do not revoke existing TableSession records. Deactivating a table is a separate action that also revokes its active sessions.
- The global revoke endpoint reports how many stored QR tokens it revoked and does not issue replacements. Printed QR codes must be replaced after rotation or global revocation.
- Raw QR tokens, QR URLs, raw access codes, and login-capable data must not be recorded in logs, error messages, or later list/detail responses.

## Order Review Policy — future scope

The Orders page is not implemented. When implemented, the intended first version is read-only: search/filter and inspect items, price snapshots, payment state, and available activity history. It must not change order status, confirm delivery, or perform Cancellation/Refund operations. State transitions continue through operational Kitchen and Service APIs in the `orders` Domain.

## Dashboard Content

- `today_order_count`: orders created on the current restaurant-local date, based on `created_at` and the restaurant timezone; pending-payment orders are included.
- `pending_payment_count`: orders whose status is `PENDING_PAYMENT` when the response is generated.
- `queued_count`, `in_preparation_count`, and `ready_count`: current orders in the corresponding states when the response is generated; these counts are not limited to orders created today.
- `completed_today_count`: orders whose `delivered_at` falls on the current restaurant-local date.
- Available menu items (`is_available=True` and an active Category) and active tables (`is_active=True`).
- Order-intake state, opening/closing times, and timezone from restaurant settings.

Current-state counters are snapshots at response-generation time. The dashboard does not show an amount labelled “revenue.” Until Refund and financial reconciliation rules are defined, order counts and Payment state must not be presented as confirmed revenue.

## UX and Interface Principles

- Persian is the default language and the overall direction is RTL; technical values such as identifiers and phone numbers use LTR direction.
- Desktop uses a persistent Sidebar or Navigation with central content; mobile uses collapsible navigation and single-column forms.
- Create/edit forms expose field errors, server errors, loading state, and successful completion.
- Resetting an access code, rotating/revoking QR, globally revoking QR, and deactivating a table are sensitive operations and require explicit confirmation and a clear result message.
- Tables and staff lists use server-side search, filtering, and pagination; large collections must not be loaded entirely into browser memory.
- Forms provide associated labels, predictable focus order, and screen-reader-friendly status messages.
- Reuse shared frontend design tokens instead of copying independent CSS/color systems into each page.

## Remaining Scope

- The Management Orders page and its manager order-search API;
- broader catalog write workflows for ingredients, add-ons, and their associations in the React manager UI;
- accounting, net profit, and formal revenue reporting;
- inventory and ingredient stock management;
- multi-branch support;
- creating or promoting another Manager from an operational Manager account;
- viewing or managing CUSTOMER accounts from the Staff page;
- changing order status or confirming delivery from a future Orders page;
- granting Django `is_staff`, `is_superuser`, or Django permissions through the staff UI.

## Related Documents

- [Management Class Design](../05-modeling/management-class-design.en.md)
- [Management API Outline](api-outline.en.md)
- [Table and QR Management Runbook](../08-operations/table-qr-admin-runbook.en.md)
- [ADR-0009](../07-decisions/0009-management-interface-and-backend-boundaries.en.md)
