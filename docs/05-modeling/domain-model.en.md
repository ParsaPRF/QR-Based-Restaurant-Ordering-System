# Domain Model — Current Entities and Future Concepts

## Current Django entities

| App | Implemented entities | Notes |
|---|---|---|
| Identity | `User` | custom `AbstractUser`, unique phone, `phone_verified_at`, `token_version` |
| Customer Auth | `RevokedAccessToken` | OTP challenge is Redis state, not an ORM entity |
| Catalog | `Category`, `Addon`, `MenuItem`, `MenuItemAddon` | `MenuItem` is the current code name for the conceptual Food; `MenuItemAddon` is the Food/AddOn association |
| Tables | `RestaurantTable`, `TableSession` | QR/access/session token digests stored |
| Restaurant Settings | `RestaurantSettings` | singleton row, one shared hours window and timezone |
| Orders | `Order`, `OrderItem`, `OrderItemAddon` | order/item price and name snapshots; checkout idempotency |
| Payments | `Payment`, `PaymentAttempt` | one Payment per Order; retries are Attempts |

## Important relationships

- `Category` 1-to-many `MenuItem`.
- `MenuItem` many-to-many `Addon` through `MenuItemAddon`; the association stores its own price/availability.
- `RestaurantTable` 1-to-many `TableSession` and historical `Order` records.
- `User` 1-to-many `Order`; each order is attached to one table and one table session.
- `Order` 1-to-many `OrderItem`; each item may have `OrderItemAddon` rows.
- `Order` one-to-one `Payment`; `Payment` one-to-many `PaymentAttempt`.

## Concepts not implemented as entities

- `OTPChallenge`: stored temporarily in Redis and consumed atomically; no PostgreSQL model.
- `StaffUser`, `Role`, `Permission`: current staff accounts are `identity.User`; access is gated by `is_staff`.
- `CancellationRequest`, `Refund`, `OrderStatusHistory`, `OrderItemStatusHistory`: conceptual/future design only.
- `Notification`, `NotificationAttempt`, `NotificationTemplate`: no dedicated model/app; OTP is sent through a service in Customer Auth.

## Domain rules reflected in code

- Checkout trusts identifiers and quantities, never client-supplied prices.
- Food and add-on labels/prices are snapshotted for the historical order.
- One Checkout creates one independent Order and one logical Payment.
- Payment attempts are recorded separately and share the Payment.
- Only verified successful payments are returned in the kitchen query.
- `OrderItem` preparation state is independent from aggregate `Order.status`.
- Internal amounts are whole Toman Decimal values.

See the current [implementation status](../02-requirements/implementation-status.en.md) and [ERD](erd.en.md). Modeling documents are not a substitute for reading Django models/migrations.
