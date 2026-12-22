> **Status note:** This is a conceptual class-design artifact and may include abstractions not represented as concrete runtime classes. The current runtime implementation and API ownership are documented in [management-panel-design.fa.md](../06-system-design/management-panel-design.fa.md) and [project-structure.fa.md](../04-architecture/project-structure.fa.md).

# Management Class Design — Dashboard and Domain Boundaries

**Status:** Historical conceptual design, not an exact runtime class map. In `main@5876477`, `ManagementDashboardView`, the dashboard summary service and `IsManager` are implemented, while Catalog, Staff, Tables and Settings operations live in their owning Domain APIs. Some DTOs, classes and proposed capabilities in this document remain design-only. See the [current Management panel design](../06-system-design/management-panel-design.fa.md), [project structure](../04-architecture/project-structure.fa.md) and [View function reference](../09-reference/view-function-reference.fa.md) for runtime details.

## Goal

This document describes the backend structure behind the React feature at `/management`. The Django app named `management` owns only the Dashboard and genuinely cross-domain management aggregation. Catalog, table, staff, order, and settings CRUD remain in their owning Domains.

## Authentication and Management Access Scope

- The manager account must be created before sign-in by a Superuser or trusted provisioning process, be active, and have `staff_role=MANAGER`. OTP verifies control of a phone number; it does not grant a management role. The current OTP flow may create a `CUSTOMER` account for an unknown number, which must be denied access to the portal and management APIs.
- `IsManager` is a shared permission in `identity` and must be applied to every management endpoint, both in the `management` app and in APIs owned by other Domains. Its edge to the Dashboard in the class diagram is representative, not exclusive to the Dashboard.
- The first-version Staff API covers only `KITCHEN` and `SERVICE` accounts. `CUSTOMER` and `MANAGER` accounts, the current manager's own account, promotion to `MANAGER`, and Django permissions are outside this workflow. The backend must enforce these constraints.
- The first-version Orders page is read-only: search and inspection are allowed, but status changes, delivery confirmation, cancellation, and refunds are not performed there.
- A table access code is shown in raw form only when created/reset; only its hash is stored. QR tokens are stored only as digests; the raw token or QR image containing it is returned only by the corresponding create/rotate operation and cannot be retrieved later. Rotation invalidates the previous token; raw values must never enter logs or error messages. Table deactivation must go through the `tables` Domain so active sessions are revoked. Access-code reset, QR rotation, and table activation/deactivation require explicit confirmation.

## Proposed Central Classes

| Class | Responsibility | Proposed location |
|---|---|---|
| `ManagementDashboardView` | Receives the Dashboard request, enforces permission, and returns the response | `apps/management/views/` |
| `ManagementDashboardService` | Runs read-only aggregate queries across Domains and computes metrics | `apps/management/services/` |
| `ManagementDashboardSerializer` | Validates/serializes the Dashboard output DTO | `apps/management/serializers/` |
| `DashboardSummary` | Computed, non-persistent response data structure | DTO in the Service or Serializer layer |
| `IsManager` | Shared DRF permission reused by every management API, including APIs in the owning Domains | `apps/identity/permissions.py` |

These are design roles, not existing classes. File and Function/Class shapes may follow the actual code conventions during implementation without changing responsibility boundaries.

## DashboardSummary — Computed DTO

Proposed initial fields:

| Field | Meaning |
|---|---|
| `business_date` | Restaurant-local date derived from the configured timezone |
| `generated_at` | Time when the response was generated |
| `today_order_count` | Orders created on the current restaurant-local date |
| `pending_payment_count` | Orders with `PENDING_PAYMENT` status at read time |
| `queued_count` | Current orders in `QUEUED` |
| `in_preparation_count` | Current orders in `IN_PREPARATION` |
| `ready_count` | Current orders in `READY` |
| `completed_today_count` | Orders delivered on the current restaurant-local date, based on `delivered_at` |
| `active_menu_item_count` | Menu items visible in the public menu (`is_available=True` and an active category) |
| `active_table_count` | Active restaurant tables |
| `orders_enabled` | Whether new-order intake is enabled |
| `opening_time` / `closing_time` | Configured operating hours |
| `timezone` | Timezone used by the Dashboard |

`today_order_count` counts all orders created on the current restaurant-local date using `created_at`, including `PENDING_PAYMENT` orders. Current-state counters (`pending_payment_count`, `queued_count`, `in_preparation_count`, and `ready_count`) are snapshots at response-generation time and are not limited to orders created today. `completed_today_count` is based on `delivered_at` and the restaurant-local date. `active_menu_item_count` includes only menu items visible for sale with `is_available=True` and an active Category. Exact query and pagination behavior will be finalized in the API contract during implementation.

### Excluded from the First Dashboard Version

- “Revenue” or profit: the Refund lifecycle and financial reconciliation rules are not complete.
- Inventory or ingredient-low-stock alerts: the current Domain model has no Inventory capability.
- Staff-performance KPIs: their definitions have not been established.

## Request Flow

```mermaid
sequenceDiagram
    participant M as Manager
    participant FE as React /management
    participant AUTH as Existing Customer Auth
    participant VIEW as ManagementDashboardView
    participant PERM as IsManager
    participant SVC as ManagementDashboardService
    participant DB as PostgreSQL / Domain Models
    Note over M,AUTH: The active MANAGER account must be provisioned in advance by a Superuser or trusted process.
    M->>FE: Enter mobile number and OTP
    FE->>AUTH: OTP Request / Verify
    AUTH-->>FE: Access JWT and Refresh Cookie
    FE->>AUTH: GET staff/me/
    alt Profile belongs to an active account with MANAGER role
        AUTH-->>FE: staff_role=MANAGER
        FE->>VIEW: GET management/dashboard + Bearer
        VIEW->>PERM: Check active User with MANAGER role
        PERM-->>VIEW: Allow
        VIEW->>SVC: Build DashboardSummary
        SVC->>DB: Read-only Orders / Catalog / Tables / Settings queries
        DB-->>SVC: Aggregate data
        SVC-->>VIEW: DTO
        VIEW-->>FE: Dashboard JSON
    else Unknown number, inactive account, or non-MANAGER role
        AUTH-->>FE: Profile rejected / access denied
        FE-->>M: Management sign-in is denied
    end
```

## Domain Ownership of CRUD

| Management UI area | Owning Domain | Target operations |
|---|---|---|
| Catalog | `catalog` | Categories, MenuItem, Ingredient, Addon, associations, and prices |
| Tables | `tables` | RestaurantTable, activation/deactivation with session revocation, access codes, and QR rotation with one-time secret display |
| Staff | `identity` | Create/edit/deactivate only `KITCHEN` and `SERVICE` accounts |
| Orders | `orders` | Read-only search, filtering, and review; no status changes or delivery confirmation in the first version |
| Settings | `restaurant_settings` | Public profile, operating hours, timezone, and `orders_enabled` |

The proposed `management_api/` package in each Domain is the home for management-specific Views, Serializers, URLs, and any required application Services. Core models and validation rules remain in that Domain.

## Dependency Principles

1. `management` may depend on Domain models/services for read-only Dashboard aggregation; Domains must not depend on `management`.
2. Writes go through the owning Domain API and its Services.
3. Price calculation, availability validation, order snapshots, payment verification, and order-state transitions must not be duplicated in Management.
4. Dashboard queries should be aggregate and read-only; control N+1 access with `annotate`, `aggregate`, `select_related`, or `prefetch_related` as appropriate.
5. Every API enforces backend permissions. The frontend route guard is only a user-experience control.

## Persistence and Migrations

Initially, `DashboardSummary` is an in-memory DTO; no Django model or migration is created. If saved dashboard preferences, saved reports, or management audit logs are needed later, each requirement must be separately analyzed and documented with its own model/ADR.

## Related Documents

- [Unified Class Diagrams](class-diagrams.en.md)
- [Management Panel Design](../06-system-design/management-panel-design.en.md)
- [ADR-0009](../07-decisions/0009-management-interface-and-backend-boundaries.en.md)
