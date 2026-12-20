# Architecture Overview — Current Implementation

## Architecture style

The backend is a **Modular Monolith**: one Django deployment with domain Django apps. React is a separate build, served by Nginx in the Docker demo. Modules are not independently deployed microservices.

## Runtime components

| Component | Current technology | Responsibility / state |
|---|---|---|
| Customer/staff frontend | React 19 + Vite 8 | Customer menu, table, cart, checkout, order tracking, staff OTP and kitchen pages |
| Reverse proxy/static server | Nginx | Serves React, proxies `/api/` and `/admin/`, exposes static/media volumes |
| Backend | Python 3.13, Django 5.2, DRF | APIs, domain rules, auth, Checkout, payments |
| Database | PostgreSQL 17 | Persistent users, catalog, table sessions, orders, payments |
| Temporary store | Redis 8 | OTP challenge, cooldown and rate-limit counters |
| SMS | Kavenegar adapter / Console demo | Called directly from Customer Auth; no separate Notifications Django app |
| Payment | ZarinPal REST API v4 adapter | Payment request and server-side Verify |

## Django apps in the repository

| App | State and ownership |
|---|---|
| `identity` | Implemented; custom `User` extends `AbstractUser`, owns phone, token version, and operational `staff_role` (`CUSTOMER`, `KITCHEN`, `SERVICE`, `MANAGER`) |
| `customer_auth` | Implemented; OTP, SMS dispatch, Redis rate limiting, JWT issue/refresh/logout/revocation |
| `catalog` | Implemented; Category, MenuItem, Addon, MenuItemAddon, Ingredient, MenuItemIngredient, and public menu API |
| `tables` | Implemented; RestaurantTable, TableSession, QR/manual validation and access rate limiting |
| `restaurant_settings` | Implemented; singleton opening hours, timezone and order intake |
| `orders` | Implemented; Order, OrderItem, OrderItemAddon, OrderActivity, Checkout, customer history, Kitchen preparation, and Service handover |
| `payments` | Implemented; Payment, PaymentAttempt and ZarinPal gateway request/Verify |
| `staff_access` | No separate app; operational access uses `identity.User.staff_role` and the `IsKitchenStaff` / `IsServiceStaff` permission classes. Django `is_staff` controls Django Admin access only. |
| `notifications` | No separate app/model; OTP delivery is a service within Customer Auth |

## Main request flows

### Customer identity/session

1. Frontend fetches a CSRF token.
2. OTP request/verification is protected by CSRF and Redis-based rate controls.
3. Successful verification creates/retrieves `identity.User`, returns a short-lived Access JWT and sets a rotating HttpOnly Refresh cookie.
4. Access JWT stays in frontend memory. Refresh cookie restores authentication after reload or Access expiry.
5. Logout revokes the current Access JTI and corresponding refresh token; logout-all increments `token_version`.

### Table context

QR or manual verification creates `TableSession`. The raw token is returned to the frontend and its digest is stored in PostgreSQL. The frontend stores it in `sessionStorage` and sends it in `X-Table-Session`. Successful OTP attaches the authenticated customer to that session.

### Checkout/payment/kitchen

Checkout validates customer, active table session, restaurant hours, menu availability and current prices. The backend creates an Order with price snapshots and one logical Payment inside a database transaction. Payment initiation then calls the ZarinPal adapter. Only successful server-side Verify moves the order to a kitchen-visible state. `IsKitchenStaff` restricts kitchen APIs to `KITCHEN`/`MANAGER`; `IsServiceStaff` restricts the READY queue and delivery confirmation to `SERVICE`/`MANAGER`. Delivery persists `delivered_at`, `delivered_by`, and an `ORDER_DELIVERED` `OrderActivity` event.

## Persistence boundaries

- PostgreSQL is the source of truth for persistent business data.
- Redis is temporary state only; OTP challenges and rate-limit data may be lost on Redis restart.
- Raw QR and table-session tokens are not stored; only digests are persisted.
- The OTP challenge is not a Django ORM model.

## Target Management Architecture (Future Design; Not Current Runtime)

The React management interface remains at `/management`. The planned Django app `management` provides the dashboard and cross-domain aggregations; write-capable APIs stay in their owning Domains (`catalog`, `tables`, `identity`, `orders`, and `restaurant_settings`) and are exposed under the shared `/api/v1/management/` namespace.

Sign-in reuses the existing OTP/JWT flow. After reading the existing profile, the frontend accepts only the `MANAGER` role for the management interface; every management endpoint independently enforces the `MANAGER` permission on the backend. `MANAGER` is not the same as Django `is_staff`.

Initially, the dashboard is a computed read model/DTO and requires no dedicated database table or migration. See [Management Panel Design](../06-system-design/management-panel-design.en.md), [Management Class Design](../05-modeling/management-class-design.en.md), and ADR-0009 for the target design.

## Known gaps

- CancellationRequest, Refund, and independent notification history are not implemented. Coarse operational staff roles are implemented; fine-grained management permissions and a full React management portal are not.
- Pending-payment expiration/cleanup is not implemented.
- Customer-facing logout control and a full React management panel are absent.
- Current Docker Compose is a local HTTP demo (`DJANGO_DEBUG=True`), not production topology.
