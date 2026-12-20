# Implementation Status — 2026-12-20

**Source baseline:** `main` at `1cefa35`. Capability statements below were checked against the repository tree and runtime code at this commit. Test results in the Validation Boundary are historical, time-bounded evidence; this documentation update does not claim that those suites were rerun.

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
| Public menu and food detail (FR-001–004) | Implemented | `GET /api/v1/catalog/menu/` and `GET /api/v1/catalog/items/{id}/`; both responses also include each item's active ingredients |
| QR and manual table identification (FR-001–002, FR-043–046) | Implemented | QR resolve, manual verify, Admin token rotation and PNG generation |
| Active table session and customer attachment | Implemented | `TableSession`; `X-Table-Session`; one customer cannot take over another's session |
| Menu/category/add-on management (FR-037–042) | Implemented | Django Admin; category icon key and uploaded `MenuItem.image` |
| Menu-item ingredient management and customer display | Implemented | `Ingredient` and `MenuItemIngredient` models; Django Admin management; active ingredients are included in menu and item-detail API responses; `MenuItemDetailsPage` renders `IngredientAccordion` with ingredient name, quantity, unit, description, and optional marker |
| Customer OTP account (FR-014–017) | Implemented | custom `identity.User`, six-digit, single-use OTP |
| OTP rate limiting | Implemented | Redis fixed-window counters; phone 5/15 min, IP 50/15 min, 60-second cooldown |
| Customer token restoration | Implemented | 10-minute Access JWT; 7-day rotating HttpOnly refresh cookie; CSRF; token version and access-token revocation |
| Logout API | Implemented | current-session and logout-all endpoints; no customer-facing logout control was found in the current UI |

## Orders, Payments, Kitchen, and Service

| Capability / Requirement | Current state | Evidence / limitation |
|---|---|---|
| Cart and add-on quantities (FR-006–012) | Implemented | React cart; distinct configurations remain separate lines |
| Checkout and price validation (FR-020–023) | Implemented | backend recomputes amounts, snapshots catalog values, validates table/customer/hours |
| Checkout idempotency | Implemented | `Idempotency-Key`, request fingerprint, unique customer/key constraint |
| Order history/details (FR-018–019, FR-028) | Implemented | customer-scoped `GET /orders/` and `GET /orders/{uuid}/`; no separate invoice endpoint |
| ZarinPal payment request and Verify (FR-024–027) | Implemented in code; external test pending | REST API v4 adapter, callback Verify and kitchen gating; a real Sandbox transaction with valid credentials must be tested separately |
| Payment retry | Implemented with restrictions | retries use `PaymentAttempt`; unknown outcomes require reconciliation before a new attempt |
| Kitchen queue/status (FR-030–035) | Implemented | paid orders only; queue GET for `KITCHEN` and `MANAGER`; item transitions `QUEUED → IN_PREPARATION → READY`; 5-second UI polling |
| Order handover/completion (FR-036) | Implemented | `SERVICE` and `MANAGER` can confirm delivery for READY orders; Kitchen cannot complete/deliver; `delivered_at` and `delivered_by` are persisted |
| Order activity history | Implemented | `OrderActivity` records `ITEM_STATUS_CHANGED`, `ORDER_READY`, and `ORDER_DELIVERED` events |
| Same-day delivered kitchen history | Implemented | kitchen queue also returns orders completed/delivered on the current local date |
| Pending-payment timeout/expiry (FR-029) | Not implemented / TBD | `EXPIRED` exists in the Order enum, but no automatic expiration/cleanup workflow was found |

## Management, Cancellation, and Notifications

| Capability / Requirement | Current state | Evidence / limitation |
|---|---|---|
| Restaurant settings and shared opening hours (FR-051–054) | Implemented | singleton `RestaurantSettings`; timezone; `orders_enabled`; overnight schedules are rejected |
| Operational staff roles | Implemented | `identity.User.staff_role` supports `CUSTOMER`, `KITCHEN`, `SERVICE`, and `MANAGER`; API access is enforced by role-specific DRF permissions |
| Staff sign-in | Implemented | shared OTP flow; `GET /customer-auth/staff/me/` returns the authenticated staff role; customer accounts receive 403 |
| Staff account management | Implemented through Django Admin | Admin creates the name, phone number, and role; `is_staff` is a separate Django Admin permission and is not required for operational staff access |
| Manager operational access | Implemented | `MANAGER` can use both Kitchen and Service workflows; a dedicated React management portal is outside this MVP |
| React management portal | Not implemented | current management routes render placeholders; use Django Admin |
| Django Management app and management APIs | Not implemented | The `management` app and `/api/v1/management/` namespace are documented as target design but do not exist in the runtime |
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

1. Fine-grained management permissions for individual admin operations and a full React management portal; current operational Kitchen/Service roles are implemented.
2. Cancellation eligibility, review authority, refund provider flow and audit history.
3. Pending-payment expiry, resource release, and reconciliation policy.
4. React management portal and finer-grained permissions for catalog, table, and restaurant-settings administration; staff accounts are currently managed through Django Admin.
5. Real ZarinPal Sandbox and Kavenegar account/template verification.
6. Production HTTPS/cookie/security settings, backups, observability, retention and deployment.
7. Trusted reverse-proxy client IP configuration for rate limiting; current views use `REMOTE_ADDR` while Nginx forwards proxy IP headers.

## Validation boundary

On the `main` baseline, the targeted command `python backend/manage.py test apps.orders apps.customer_auth --verbosity 1` passed 91 tests. This does **not** establish that the full backend suite or every app has been tested. On `feature/ingredient-management`, `python manage.py test apps.catalog` was run from `backend` and passed all 23 Catalog tests.

Frontend validation passed with `npm --prefix frontend run lint` and `npm --prefix frontend run build`. Backend and frontend Docker images were built; DB, Redis, and backend reported Healthy in the checked Compose run. The staff workflow from OTP login through kitchen preparation and service delivery confirmation was also manually exercised.

A real ZarinPal Sandbox transaction and live Kavenegar delivery were not confirmed by this report. Verify them separately with valid provider credentials before relying on those external integrations. Use `python backend/manage.py test` for the full backend test suite.
