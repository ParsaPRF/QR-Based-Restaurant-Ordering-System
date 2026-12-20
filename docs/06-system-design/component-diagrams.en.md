# System Component Diagrams — Current Runtime

## Component view

```mermaid
flowchart LR
    Customer[Customer browser] --> FE[React + Vite]
    Staff[Kitchen / Service browser] --> FE
    FE -->|REST / JSON| NGINX[Nginx]
    NGINX -->|/api/| API[Django REST Framework]
    NGINX -->|/admin/| ADMIN[Django Admin]
    API --> DB[(PostgreSQL)]
    API --> REDIS[(Redis)]
    API --> SMS[Kavenegar or Console SMS]
    API --> ZP[ZarinPal REST API v4]
```

The current backend apps are `identity`, `customer_auth`, `catalog`, `tables`, `restaurant_settings`, `orders`, and `payments`. Operational roles are stored in `identity.User.staff_role`: Kitchen APIs use `IsKitchenStaff` (`KITCHEN`, `MANAGER`) and Service handover APIs use `IsServiceStaff` (`SERVICE`, `MANAGER`). Django `is_staff` only gates Django Admin. SMS is a service inside Customer Auth; no separate Staff Access or Notifications Django app exists.

## Customer authentication sequence

```mermaid
sequenceDiagram
    participant C as Customer
    participant FE as React
    participant API as Django API
    participant R as Redis
    participant DB as PostgreSQL
    participant SMS as SMS provider
    C->>FE: Enter phone number
    FE->>API: GET csrf/
    API-->>FE: CSRF cookie + token
    FE->>API: POST otp/request
    API->>R: Atomically check limits and save OTP digest
    API->>SMS: Send OTP
    FE->>API: POST otp/verify + CSRF
    API->>R: Verify/consume OTP atomically
    API->>DB: Create/retrieve verified User
    API-->>FE: Access JWT + HttpOnly Refresh cookie
```

## Checkout and payment sequence

```mermaid
sequenceDiagram
    participant C as Customer
    participant FE as React
    participant O as Orders
    participant DB as PostgreSQL
    participant P as Payments
    participant Z as ZarinPal
    participant K as Kitchen
    C->>FE: Confirm cart
    FE->>O: POST checkout + Bearer + table session + idempotency key
    O->>DB: Validate and create Order/Items/Payment atomically
    O-->>FE: Order and Payment
    FE->>P: POST payment request
    P->>Z: Request payment
    Z-->>FE: Redirect URL
    Z-->>P: Browser callback (Authority, Status)
    P->>Z: Server-side Verify
    P->>DB: Mark Payment success and Order queued
    K->>DB: Query paid eligible orders
```

## Security boundaries

- Access JWT is held in React memory; refresh token is an HttpOnly cookie.
- Auth POST requests use CSRF protection.
- OTP state and rate-limit counters live in Redis; no fail-open fallback exists.
- Checkout recalculates trusted prices and validates the attached TableSession.
- Kitchen queries enforce successful Payment server-side and role-specific access; Service delivery is separately restricted to `SERVICE`/`MANAGER`.
- `OrderActivity` records operational status and delivery events with the acting User.
- Callback browser redirects do not replace provider Verify.

Cancellation/Refund sequence diagrams are intentionally omitted from the current runtime view because those workflows are not implemented.

## Target Management Portal View (Future Design; Not Current Runtime)

```mermaid
flowchart LR
    M[Manager: MANAGER role] --> FE[React: /management]
    FE -->|REST + Bearer JWT| API[Namespace: /api/v1/management/]
    API --> DASH[apps.management: Dashboard]
    API --> CAT[catalog: management_api]
    API --> TAB[tables: management_api]
    API --> ID[identity: management_api]
    API --> ORD[orders: management_api]
    API --> SET[restaurant_settings: management_api]
    DASH -->|Read-only aggregation| CAT
    DASH -->|Read-only aggregation| TAB
    DASH -->|Read-only aggregation| ORD
    DASH -->|Read-only aggregation| SET
    ID --> AUTH[Existing OTP / JWT]
    API --> PERM[Backend IsManager permission]
```

This diagram describes the target architecture. `apps.management` owns the Dashboard and read aggregations; writes for each area are performed by that Domain's API. The design has no separate login system, User model, or Dashboard database table.
