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

## 4. Staff, Kitchen, and Service Handover

1. A manager creates staff accounts in Django Admin with phone number, first name, last name, and `staff_role`. `is_staff` only controls Django Admin access and is not required for operational staff access.
2. Staff reuse the OTP authentication flow. After sign-in, Frontend reads the role from `GET /api/v1/customer-auth/staff/me/`; a `CUSTOMER` account is denied access to staff pages.
3. Operational roles are `KITCHEN`, `SERVICE`, and `MANAGER`. `MANAGER` can use both operational workflows.
4. `KITCHEN` reads paid active orders and same-day delivered history through `GET /api/v1/orders/kitchen/`. Kitchen staff cannot deliver or complete an order.
5. Kitchen staff transition each OrderItem through `QUEUED → IN_PREPARATION → READY`. The aggregate Order becomes `READY` only when every item is READY; `ready_at` is set at that point.
6. `SERVICE` reads ready orders through `GET /api/v1/orders/service/ready/`, ordered oldest-ready first by default.
7. After confirming the handover, Service posts to `POST /api/v1/orders/service/orders/{order_id}/deliver/`. Backend sets the Order to `COMPLETED` and stores `delivered_at` and `delivered_by`.
8. `OrderActivity` records item-status changes, order-ready events, and delivery events with actor, order, timestamp, and before/after status.
9. Kitchen and Service pages refresh through five-second REST polling. Kitchen wait time is measured from `created_at`; Service wait time since readiness is measured from `ready_at`.

## 5. Workflows Not Implemented

Cancellation review, Refund initiation/verification, automatic pending-payment expiry, independent notification history, and the React management portal are not current runtime workflows. Operational Kitchen/Service/Manager roles are implemented, but they are not a full restaurant-management portal. Do not treat conceptual diagrams as evidence that unimplemented workflows exist.
