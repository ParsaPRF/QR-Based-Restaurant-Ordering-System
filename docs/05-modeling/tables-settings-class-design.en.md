# Tables and Restaurant Settings — Current Implementation

## `RestaurantTable`

Implemented fields include UUID id, unique table number, QR token digest, hashed six-digit manual access code, active flag, deactivation timestamp and audit timestamps. QR token rotation invalidates the previously printed QR. Raw QR token is returned once and only its SHA-256 digest is persisted.

Django Admin provides `Rotate QR token for one selected table`, which requires exactly one selected row, generates a PNG and displays the customer URL `FRONTEND_BASE_URL/q/<token>`.

## `TableSession`

A table-session record contains table FK, nullable customer FK, unique token digest, `ACTIVE | EXPIRED | REVOKED` status, expiry, last activity and optional revocation timestamp. Default session lifetime is 14,400 seconds (4 hours). The raw token is returned once to the browser; requests use `X-Table-Session`.

A verified customer is attached after OTP. A session already attached to another customer cannot be reassigned. Deactivating a table revokes its active sessions.

## `RestaurantSettings`

A singleton row (`id=1`) stores `opening_time`, `closing_time`, `orders_enabled`, `timezone` and `updated_at`. The configured IANA time zone is used to evaluate operating hours. The model rejects `opening_time >= closing_time`; overnight opening windows are not supported in the MVP.

Checkout accepts orders only when `orders_enabled=True` and current restaurant-local time is within the configured half-open interval.

## Current limits

- One shared opening/closing window for every day; no weekday/holiday calendar.
- No multiple branches/locations.
- Manual table access is rate limited through Redis.
