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
| `identity` | Implemented; custom `User` extends `AbstractUser`, owns phone and token version |
| `customer_auth` | Implemented; OTP, SMS dispatch, Redis rate limiting, JWT issue/refresh/logout/revocation |
| `catalog` | Implemented; Category, MenuItem, Addon, MenuItemAddon, public menu API |
| `tables` | Implemented; RestaurantTable, TableSession, QR/manual validation and access rate limiting |
| `restaurant_settings` | Implemented; singleton opening hours, timezone and order intake |
| `orders` | Implemented; Order, OrderItem, OrderItemAddon, Checkout, customer history and kitchen operations |
| `payments` | Implemented; Payment, PaymentAttempt and ZarinPal gateway request/Verify |
| `staff_access` | No separate app/model; staff access currently uses shared User and Django `is_staff` |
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

Checkout validates customer, active table session, restaurant hours, menu availability and current prices. The backend creates an Order with price snapshots and one logical Payment inside a database transaction. Payment initiation then calls the ZarinPal adapter. Only successful server-side Verify moves the order to a kitchen-visible state. Kitchen endpoints require Django `is_staff` and only return paid orders.

## Persistence boundaries

- PostgreSQL is the source of truth for persistent business data.
- Redis is temporary state only; OTP challenges and rate-limit data may be lost on Redis restart.
- Raw QR and table-session tokens are not stored; only digests are persisted.
- The OTP challenge is not a Django ORM model.

## Known gaps

- CancellationRequest, Refund, notification history, and detailed staff roles are not implemented.
- Pending-payment expiration/cleanup is not implemented.
- Customer-facing logout control and a full React management panel are absent.
- Current Docker Compose is a local HTTP demo (`DJANGO_DEBUG=True`), not production topology.
