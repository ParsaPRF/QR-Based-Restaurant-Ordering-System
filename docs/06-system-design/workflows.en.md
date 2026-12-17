# System Workflows — Current MVP

## 1. QR and table context

1. An administrator creates a RestaurantTable and sets a six-digit manual access code in Django Admin.
2. The administrator selects exactly one table and runs `Rotate QR token for one selected table`.
3. Django generates a random QR token, stores only its digest, and renders a PNG for `FRONTEND_BASE_URL/q/<token>`.
4. The customer scans the QR or submits table number/access code.
5. The backend validates the table, rate limits manual attempts through Redis, and creates a TableSession.
6. The browser stores the raw TableSession token in `sessionStorage` and sends it as `X-Table-Session`.
7. On table deactivation, active sessions are revoked. TableSession TTL defaults to four hours.

## 2. OTP authentication and session restoration

1. Frontend fetches a CSRF token.
2. Customer requests OTP. Redis atomically checks phone/IP fixed-window limits and cooldown, then stores an HMAC digest with a 120-second TTL.
3. SMS service sends through configured provider. In local Docker Demo, `SMS_PROVIDER=console` writes the OTP to backend logs; this is DEBUG-only. Kavenegar requires an API key and template.
4. Customer submits OTP with CSRF token. Redis atomically verifies and consumes the challenge; maximum attempts are five.
5. Backend creates/retrieves `identity.User`, returns a 10-minute Access JWT and sets a 7-day HttpOnly Refresh cookie.
6. Frontend holds Access JWT in memory and attaches the customer to the active TableSession.
7. After reload or Access expiry, Frontend refreshes through the cookie with CSRF. Refresh tokens rotate and old tokens are blacklisted.
8. Logout revokes current Access JTI and matching Refresh; logout-all increments `token_version`.

## 3. Checkout and payment

1. Frontend submits menu item/add-on identifiers and quantities, plus `Idempotency-Key` and `X-Table-Session`.
2. Backend validates the customer, the active session attached to that customer, table status, `orders_enabled`, restaurant timezone/hours, and current catalog availability/prices.
3. Backend calculates totals using Decimal Toman values, creates price snapshots, one Order and one logical Payment inside a database transaction.
4. Frontend requests payment initiation. The Payments adapter creates a PaymentAttempt and requests a ZarinPal payment URL.
5. ZarinPal returns the browser to the GET callback with `Authority` and `Status`.
6. Backend verifies the attempt server-to-server with ZarinPal. Only verified success marks Payment successful and moves Order to `QUEUED`.
7. Unknown transport outcomes are not treated as success and require reconciliation before a retry.

## 4. Kitchen and customer tracking

1. Staff signs in through OTP; kitchen APIs require Django `is_staff`.
2. Kitchen queue returns only Orders whose Payment is successful and status is eligible.
3. Staff moves each item from `QUEUED` to `IN_PREPARATION` to `READY`.
4. When all items are READY, the aggregate Order becomes READY.
5. Staff can complete the Order; the current code does not define a separate kitchen/manager role.
6. Customer order detail and kitchen queue refresh through REST polling at five-second intervals.

## 5. Not implemented workflows

Cancellation review, Refund initiation/verification, automatic pending-payment expiry, separate notification history, and detailed staff roles are not current runtime workflows. Do not use conceptual sequence diagrams as evidence that these flows exist.
