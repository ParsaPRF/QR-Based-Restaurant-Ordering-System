# Implementation Status — 2026-12-17

**Baseline:** `main` commit `0c7c6998cbb9588c9b9e874bf375dbf84e5d4ac6`.

This document reports what is present in the repository. Requirement status (`Confirmed`/`Proposed`/`TBD`) is a product decision; implementation status is a source-code assessment. These are separate dimensions.

## Status legend

- **Implemented:** current code and routes support the capability.
- **Partially implemented:** a basic path exists, but important policy/UI/operational work remains.
- **Not implemented:** no working model/API/flow was found in the baseline.
- **Pending external verification:** code exists, but a real provider/account/environment test is still required.
- **Design only:** described in requirements/modeling, not a current runtime feature.

## Customer, Catalog, and Tables

| Capability / Requirement | Current state | Evidence / limitation |
|---|---|---|
| Public menu and food detail (FR-001–004) | Implemented | `GET /api/v1/catalog/menu/`, `GET /api/v1/catalog/items/{id}/` |
| QR and manual table identification (FR-001–002, FR-043–046) | Implemented | QR resolve, manual verify, Admin token rotation and PNG generation |
| Active table session and customer attachment | Implemented | `TableSession`; `X-Table-Session`; one customer cannot take over another's session |
| Menu/category/add-on management (FR-037–042) | Implemented | Django Admin; category icon key and uploaded `MenuItem.image` |
| Customer OTP account (FR-014–017) | Implemented | custom `identity.User`, six-digit, single-use OTP |
| OTP rate limiting | Implemented | Redis fixed-window counters; phone 5/15 min, IP 50/15 min, 60-second cooldown |
| Customer token restoration | Implemented | 10-minute Access JWT; 7-day rotating HttpOnly refresh cookie; CSRF; token version and access-token revocation |
| Logout API | Implemented | current-session and logout-all endpoints; no customer-facing logout control was found in the current UI |

## Orders, Payments, and Kitchen

| Capability / Requirement | Current state | Evidence / limitation |
|---|---|---|
| Cart and add-on quantities (FR-006–012) | Implemented | React cart; distinct configurations remain separate lines |
| Checkout and price validation (FR-020–023) | Implemented | backend recomputes amounts, snapshots catalog values, validates table/customer/hours |
| Checkout idempotency | Implemented | `Idempotency-Key`, request fingerprint, unique customer/key constraint |
| Order history/details (FR-018–019, FR-028) | Implemented | customer-scoped `GET /orders/` and `GET /orders/{uuid}/`; no separate invoice endpoint |
| ZarinPal payment request and Verify (FR-024–027) | Implemented in code; external test pending | REST API v4 adapter, callback Verify and kitchen gating; live Sandbox transaction must still be tested with valid credentials |
| Payment retry | Implemented with restrictions | retries use `PaymentAttempt`; unknown outcomes require reconciliation before a new attempt |
| Kitchen queue/status (FR-030–035) | Implemented | only paid orders are listed; item transitions `QUEUED → IN_PREPARATION → READY`; 5-second UI polling |
| Order completion (FR-036) | Partially implemented | any Django `is_staff` account can complete an order when all items are READY; a dedicated role/permission policy is absent |
| Pending-payment timeout/expiry (FR-029) | Not implemented / TBD | `EXPIRED` exists in the Order enum, but no automatic expiration/cleanup workflow was found |

## Management, Cancellation, and Notifications

| Capability / Requirement | Current state | Evidence / limitation |
|---|---|---|
| Restaurant settings and shared opening hours (FR-051–054) | Implemented | singleton `RestaurantSettings`; timezone; `orders_enabled`; overnight windows are rejected |
| React management portal | Not implemented | current management routes render placeholders; use Django Admin |
| Staff role model and fine-grained permissions | Not implemented | APIs use Django `IsAdminUser`/`is_staff`; no `staff_access` app or Role model |
| Cancellation request/review (FR-048–049) | Not implemented | no `CancellationRequest` model or API route |
| Refund lifecycle (FR-050) | Not implemented | no `Refund` model, provider refund adapter, or refund route |
| OTP SMS sending (FR-055) | Partially implemented / pending external verification | Kavenegar client exists; Docker demo defaults to `SMS_PROVIDER=console`; valid Kavenegar API key/template and live send test required |
| Delivery-attempt history (FR-057) | Not implemented as a separate domain feature | no Notification/NotificationAttempt model or independent notifications app |

## Runtime configuration observed

- Docker Compose services: PostgreSQL `17.12-alpine`, Redis `8.6.10-alpine`, Django backend, Nginx-served React frontend.
- Default host ports: frontend `8080`, PostgreSQL `5434`; Redis and backend are internal to the Compose network.
- Table session default TTL: `14400` seconds (4 hours).
- OTP: 6 digits, 120-second TTL, 60-second cooldown, 5 verification attempts.
- JWT: Access 10 minutes, Refresh 7 days, refresh rotation and blacklist enabled.
- The local demo uses HTTP and `DJANGO_DEBUG=True`; it is not a production deployment.

## Items that remain open

1. Cancellation eligibility, review authority, refund provider flow and audit history.
2. Pending-payment expiry, resource release, and reconciliation policy.
3. Fine-grained staff roles/permissions and the actor allowed to record handover.
4. Real ZarinPal Sandbox and Kavenegar account/template verification.
5. Production HTTPS/cookie/security settings, backups, observability, retention and deployment.
6. Trusted reverse-proxy client IP configuration for rate limiting; current views use `REMOTE_ADDR` while Nginx forwards proxy IP headers.

## Validation boundary

The prior targeted backend command covered `apps.customer_auth`, `apps.tables`, and `apps.orders` (119 tests were reported passing). It did **not** establish that every backend app has been tested. Run the full-suite command in the root README and frontend lint/build before release.
