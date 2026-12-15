# Tables and Restaurant Settings Class Design

This document distinguishes implemented Tables models from the restaurant-settings concept that remains planned.

## 1. `RestaurantTable` — Implemented

**Fields**
- `id: UUID` — primary key.
- `table_number: string` — unique human-readable table identifier.
- `qr_token_digest: string | null` — unique digest of the current QR token; the raw token is not stored.
- `access_code_hash: string` — password-hasher output for the six-digit manual access code.
- `is_active: boolean`
- `deactivated_at: datetime | null`
- `created_at: datetime`
- `updated_at: datetime`

**Behaviors**
- `rotate_qr_token()` generates a new unpredictable token, stores only its digest, and returns the raw token to the caller once.
- `matches_qr_token(token)` compares the supplied token with the stored digest.
- `set_access_code(code)` validates the six-digit format and stores a password hash.
- `check_access_code(code)` verifies a supplied code against the stored hash.
- `activate()` reactivates the table.
- `deactivate()` marks the table inactive and revokes its active sessions.

**Rules**
- QR tokens are unpredictable and are stored only as digests.
- Rotating a QR token invalidates the previous token.
- The manual access code is exactly six digits and is never stored in plain text.
- An inactive table cannot create a new table session or accept a new order.
- Deactivation revokes active sessions; historical records are preserved.
- A table referenced by sessions cannot be deleted because the session-to-table relation uses `PROTECT`.

<!-- BEGIN: table-qr-admin-model-en -->
## QR Code Administration — Implemented

The Django Admin action `Rotate QR token for one selected table` is available on the Restaurant Tables changelist. Exactly one table must be selected. The action creates a new QR token, renders a PNG preview, and displays the customer URL.

The URL is built as `FRONTEND_BASE_URL/q/<token>`. The raw token is generated with `secrets.token_urlsafe(32)`; `RestaurantTable.rotate_qr_token()` stores only its SHA-256 digest in `qr_token_digest` and returns the raw value once. Token matching uses constant-time comparison. Rotating the token replaces the stored digest and immediately invalidates the previously printed QR code.

The result page provides `Download QR Code (PNG)` and `Back to Tables` links. Configure `FRONTEND_BASE_URL` to a URL reachable by customer devices before generating printable codes; `localhost` refers to the device opening the link, not to the restaurant server from another phone.
<!-- END: table-qr-admin-model-en -->

## 2. `TableSession` — Implemented

**Fields**
- `id: UUID` — primary key.
- `table: FK(RestaurantTable)` — required; deletion is protected.
- `customer: FK(User) | null` — optional authenticated customer; deletion sets this reference to null.
- `token_digest: string` — unique digest of the session token.
- `status: ACTIVE | EXPIRED | REVOKED`
- `created_at: datetime`
- `last_activity_at: datetime`
- `expires_at: datetime`
- `revoked_at: datetime | null`

**Behaviors**
- `generate_token()` creates a session token and persists only its digest.
- `is_valid()` checks that the session is active and has not expired.
- `can_place_orders()` checks session validity and whether the related table is active.
- `revoke()` revokes the session and records the revocation time.

**Rules**
- A session is created only after successful QR or manual table verification.
- The raw session token is returned to the client; only its digest is stored.
- The client sends the token in the `X-Table-Session` header for endpoints that require table context.
- Sessions are created anonymously. A verified customer is attached after OTP authentication.
- A session cannot be reassigned from one customer to another.
- A valid table session alone is not sufficient to place an order: the customer must also be authenticated and attached to that session.
- Deactivating a table revokes its active sessions.
- Expired sessions are treated as expired and cannot be used for checkout.

**Indexes**
- Table + status + expiry.
- Customer + status.

## 3. `RestaurantSettings` — Implemented

The MVP stores one logical restaurant-settings record in the standalone `restaurant_settings` app.

**Fields**
- `opening_time: time`
- `closing_time: time`
- `orders_enabled: boolean`
- `timezone: string`
- `updated_at: datetime`

**Behaviors**
- `is_within_business_hours(now)`
- `can_accept_new_orders(now)`

**Rule**

A new order is accepted only when `orders_enabled = true` and the restaurant-local time is in the half-open interval `[opening_time, closing_time)`. Opening time must be earlier than closing time. Overnight schedules, weekly schedules, and holidays are not supported in the MVP. Settings are managed through Django Admin.

## Class Diagram

```mermaid
classDiagram
    class RestaurantTable {
      UUID id
      string table_number
      string qr_token_digest
      string access_code_hash
      bool is_active
      datetime deactivated_at
      rotate_qr_token()
      matches_qr_token(token)
      set_access_code(code)
      check_access_code(code)
      activate()
      deactivate()
    }

    class TableSession {
      UUID id
      string token_digest
      string status
      datetime created_at
      datetime last_activity_at
      datetime expires_at
      datetime revoked_at
      generate_token()
      is_valid()
      can_place_orders()
      revoke()
    }

    class User
    RestaurantTable "1" --> "0..*" TableSession : owns
    User "0..1" --> "0..*" TableSession : attached customer
```

## Open Decisions

- Whether business hours may cross midnight and how holidays should be handled.
- QR rotation is performed through the documented Django Admin action and requires exactly one selected table.
- Multi-restaurant support is outside the current single-restaurant MVP scope.
- A public API for reading restaurant settings is outside the MVP; the public menu and order history remain available while order intake is disabled.
