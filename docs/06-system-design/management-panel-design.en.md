# React Management Panel Design

**Status:** Target design; the pages and APIs in this document are not implemented yet. The React management routes in `main` currently render placeholders.

## Product Goal

The manager portal is the existing React interface at `/management`. Restaurant managers should operate day-to-day workflows through a Persian, RTL, responsive interface. Django Admin remains available for technical support and Superuser-level operations.

## Target Navigation Scope

| Frontend path | Page | Responsibility |
|---|---|---|
| `/management/login` | Manager sign-in | Mobile number and OTP using the existing service |
| `/management` | Dashboard | Operational counts and restaurant state |
| `/management/catalog` | Catalog management | Categories, foods, images, prices, ingredients, and add-ons |
| `/management/tables` | Table management | Create/edit tables, activation, access codes, and QR |
| `/management/staff` | Staff management | View and manage `KITCHEN` and `SERVICE` accounts only |
| `/management/orders` | Order management | Search, filter, and inspect orders and details; read-only in the first version |
| `/management/settings` | Restaurant settings | Public profile, operating hours, timezone, and order intake |

Target frontend structure:

```text
frontend/src/features/management/
├── layouts/
│   └── ManagementLayout.jsx
├── pages/
│   ├── ManagementLoginPage.jsx
│   ├── DashboardPage.jsx
│   ├── CatalogPage.jsx
│   ├── TablesPage.jsx
│   ├── StaffPage.jsx
│   ├── OrdersPage.jsx
│   └── SettingsPage.jsx
├── components/
├── services/
├── hooks/
└── styles/
```

This is the proposed structure; the current repository does not yet contain all these files. The login page must sit outside the operational layout and main navigation. After role verification, the user enters the Management Layout.

## Sign-in and Access Control

1. The manager account must be provisioned in advance by a Superuser or trusted provisioning process, be active, and have `staff_role=MANAGER`.
2. The manager enters the existing OTP flow at `/management/login`; reuse `requestOtp` and `verifyOtp`.
3. After receiving an Access JWT, the frontend reads the existing `GET /api/v1/customer-auth/staff/me/` profile.
4. Only `staff_role === 'MANAGER'` may enter the Management Layout. `CUSTOMER`, `KITCHEN`, `SERVICE`, and inactive accounts are rejected. OTP verification alone does not create manager privileges; an unknown phone that becomes a CUSTOMER through the OTP flow is also denied access.
5. On reload, the profile is recovered through the existing Refresh Cookie mechanism.
6. Every management API request, including read-only requests, must enforce `MANAGER` authorization on the backend; hiding a Sidebar item or using a Route Guard is not a security boundary.
7. `MANAGER` does not mean `is_staff` or `is_superuser`.

## Pages and Backend Ownership

| Page | Target API namespace | Owning Domain | First-version scope |
|---|---|---|---|
| Dashboard | `/api/v1/management/dashboard/` | `management` | Read-only aggregation |
| Catalog | `/api/v1/management/catalog/` | `catalog` | CRUD for categories, foods, ingredients, add-ons, and associations |
| Tables | `/api/v1/management/tables/` | `tables` | Create/edit, activation, access codes, and QR |
| Staff | `/api/v1/management/staff/` | `identity` | `KITCHEN` and `SERVICE` accounts only |
| Orders | `/api/v1/management/orders/` | `orders` | Search and review; no status mutation |
| Settings | `/api/v1/management/settings/` | `restaurant_settings` | Profile, operating hours, timezone, and order intake |

The API namespace is unified; this does not move all Views and Models into the `management` app. Exact CRUD paths and Request/Response contracts are finalized with each Domain implementation.

## Staff Management Scope

- An operational manager can view and manage only accounts with the `KITCHEN` or `SERVICE` role. The manager may create, edit, or deactivate these accounts.
- `CUSTOMER` and `MANAGER` accounts are not listed, and Staff endpoints must not allow them to be read or changed through this workflow.
- The only assignable roles on this page are `KITCHEN` and `SERVICE`. Promoting an account to `MANAGER`, changing the current manager's role, editing the manager's own account, or granting `is_staff`, `is_superuser`, or Django permissions is forbidden.
- These constraints must be enforced by the backend; limiting form options alone is insufficient.

## Table, Access-Code, and QR Security

- A table access code is displayed in raw form only once, when created or reset. The backend stores only its hash and cannot retrieve the previous raw value.
- A QR token is stored as a digest. The raw token or an image containing it is exposed to the authorized manager only as the result of the create/rotate operation.
- QR rotation must invalidate the previous token. Raw tokens, raw access codes, and login-capable data must not be recorded in logs, error messages, or subsequent responses.
- Table deactivation goes through the `tables` Domain so active sessions are revoked according to the existing behavior.
- Resetting an access code, rotating QR, and activating/deactivating a table require explicit user confirmation. Deactivation, rather than physical deletion, is the normal table-retirement workflow.

## Order Review Policy

The Orders page is read-only in the first version. A manager can search and filter orders and inspect items, price snapshots, payment state, and available activity history. The manager cannot change order status, confirm delivery, or perform Cancellation/Refund operations from this page. State transitions continue through the operational Kitchen and Service APIs in the `orders` Domain.

## Initial Dashboard Content

- `today_order_count`: orders created on the current restaurant-local date, based on `created_at` and the restaurant timezone; pending-payment orders are included.
- `pending_payment_count`: orders whose status is `PENDING_PAYMENT` when the response is generated.
- `queued_count`, `in_preparation_count`, and `ready_count`: current orders in the corresponding states when the response is generated; these counts are not limited to orders created today.
- `completed_today_count`: orders whose `delivered_at` falls on the current restaurant-local date.
- Available menu items (`is_available=True` and an active Category) and active tables (`is_active=True`).
- Order-intake state, opening/closing times, and timezone from restaurant settings.

Current-state counters are snapshots at response-generation time. The first version will not show an amount labelled “revenue.” Until Refund and financial reconciliation rules are defined, order counts and Payment state must not be presented as confirmed revenue.

## UX and Interface Principles

- Persian is the default language and the overall direction is RTL; technical values such as identifiers and phone numbers use LTR direction.
- Desktop uses a persistent Sidebar or Navigation with central content; mobile uses collapsible navigation and single-column forms.
- Create/edit forms expose field errors, server errors, loading state, and successful completion.
- Resetting an access code, rotating QR, and deactivating a table are sensitive operations and require explicit confirmation and a clear result message.
- Tables use server-side search, filtering, and pagination; large collections must not be loaded entirely into browser memory.
- Forms provide associated labels, predictable focus order, and screen-reader-friendly status messages.
- Reuse shared frontend design tokens instead of copying independent CSS/color systems into each page.

## Out of Scope for the First Version

- Accounting, net profit, and formal revenue reporting;
- Inventory and ingredient stock management;
- Multi-branch support;
- Creating or promoting another Manager from an operational Manager account;
- Viewing or managing CUSTOMER accounts from the Staff page;
- Changing order status or confirming delivery from the Orders page;
- Granting Django `is_staff`, `is_superuser`, or Django permissions through the staff UI.

## Related Documents

- [Management Class Design](../05-modeling/management-class-design.en.md)
- [Management API Outline](api-outline.en.md)
- [ADR-0009](../07-decisions/0009-management-interface-and-backend-boundaries.en.md)
