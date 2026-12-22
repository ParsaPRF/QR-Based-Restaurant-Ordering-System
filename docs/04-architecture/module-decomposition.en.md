# Backend Module Decomposition - Current Ownership

**Reference:** `main@5876477`, 2026-12-22. The backend is a Modular Monolith; these Django apps run in one deployment and share the configured database.

| Django app | Owns | Depends on / coordinates with |
|---|---|---|
| `identity` | Custom User, operational `staff_role`, token version and identity permissions | Django auth |
| `customer_auth` | CSRF, OTP, SMS provider, token issue/refresh/logout/revocation | `identity`, Redis |
| `catalog` | Category, MenuItem, Addon, MenuItemAddon, Ingredient, MenuItemIngredient | Django ORM/media |
| `tables` | RestaurantTable, QR/manual credentials and TableSession | `identity`, Redis rate limiter |
| `restaurant_settings` | Public profile, operating hours/timezone/order-intake settings and management API | Django ORM |
| `orders` | Checkout, snapshots, orders/items, Kitchen/Service workflows and OrderActivity | Catalog, Tables, Restaurant Settings, Payments |
| `payments` | Payment, PaymentAttempt and ZarinPal adapter | Orders, external provider |
| `management` | Dashboard/read aggregation, management serializers and shared URL namespace | Owning domain apps |

## Concepts without separate apps

- Staff Access is not a separate app. Staff reuse OTP; `identity.User.staff_role` stores `CUSTOMER`, `KITCHEN`, `SERVICE`, or `MANAGER`. Kitchen/Service permissions are role-scoped. Manager CRUD uses `IsManager`; Django `is_staff` remains the Django Admin gate.
- Notifications has no independent app/history/retry model. OTP sends through Customer Auth.
- Cancellation/Refund have no current runtime model or API.

## Current Management boundary

The shared route namespace is `/api/v1/management/`. URL aggregation does not transfer model or business-logic ownership to the `management` app. Dashboard aggregation belongs to `management`; Catalog, Tables, Staff, and Restaurant Settings logic stays in `catalog`, `tables`, `identity`, and `restaurant_settings`, respectively.

| Area | Runtime owner | Current status |
|---|---|---|
| Dashboard | `management` | Implemented, read-only |
| Catalog and AddOns | `catalog` | Categories, items, AddOn CRUD, per-item `addon_links` |
| Tables / QR | `tables` | List/create, access code, activation, QR rotate/revoke |
| Staff | `identity` | Provision/update KITCHEN and SERVICE; Manager is trusted-provisioned |
| Settings | `restaurant_settings` | GET/PATCH profile, hours and images |
| Manager Orders | `orders` | Manager search/review API not implemented |

## Dependency rules

- Orders owns order snapshots and operational status; it reads current Catalog values during Checkout.
- Orders coordinates table/session and Restaurant Settings validation.
- Payments owns provider-facing request/Verify and PaymentAttempt records.
- Redis is a temporary store; PostgreSQL owns persistent business records.
- Avoid circular imports and keep cross-app coordination in service functions with explicit inputs.
