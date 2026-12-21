# Implementation Status — 2026-12-21

**Source snapshot:** `feature/management-implementation` branch contents reviewed and validated on 2026-12-21. The manager dashboard/catalog work was already committed on this branch; staff and table-management changes were present in the working tree when this snapshot was prepared. This document describes the resulting implementation, not the state of `main`.

This document reports what is present in the reviewed source and the validation evidence available for this snapshot. Requirement status (`Confirmed`/`Proposed`/`TBD`) is a product decision; implementation status is a source-code assessment. These are separate dimensions.

## Status legend

- **Implemented:** current code and routes support the capability.
- **Partially implemented:** a basic path exists, but important policy/UI/operational work remains.
- **Not implemented:** no working model/API/flow is available in this snapshot.
- **Pending external verification:** code exists, but a real provider/account/environment test is still required.
- **Design only:** described in requirements/modeling, not a current runtime feature.

## Customer, Catalog, and Tables

| Capability / Requirement | Current state | Evidence / limitation |
|---|---|---|
| Public menu and food detail (FR-001–004) | Implemented | `GET /api/v1/catalog/menu/` and `GET /api/v1/catalog/items/{id}/`; both responses also include each item's active ingredients |
| QR and manual table identification (FR-001–002, FR-043–046) | Implemented | QR resolve checks token digest, expiry and table activation; manual verification remains available |
| QR token expiry and revocation | Implemented | 30-day default via `TABLE_QR_TOKEN_TTL_SECONDS`; per-table rotation/revocation and global revocation through Manager API; old tokens are invalidated on rotation/revocation |
| Table management in React | Implemented | `/management/tables`; table listing/search/pagination, create/edit, activate/deactivate, access-code reset, QR display/download/print, single/global QR revocation |
| Active table session and customer attachment | Implemented | `TableSession`; `X-Table-Session`; one customer cannot take over another's session; QR-only revoke does not revoke an existing session |
| Menu/category/add-on management (FR-037–042) | Implemented with split surfaces | Manager Catalog API/UI covers categories and menu items; ingredient/add-on domain administration not exposed as full write workflows remains in Django Admin |
| Menu-item ingredient management and customer display | Implemented | `Ingredient` and `MenuItemIngredient` models; Django Admin management; active ingredients are included in menu and item-detail API responses; `MenuItemDetailsPage` renders ingredient details |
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
| Manager login and authorization | Implemented | `/management/login`, staff-profile check, manager-only frontend guard and backend `IsManager` permission |
| Staff account management | Implemented in Management UI/API | `/management/staff`; only `KITCHEN` and `SERVICE`; server-side search/filter/pagination; create/update/deactivate; role/active changes revoke prior sessions |
| Manager dashboard | Implemented | `/management` and `GET /api/v1/management/dashboard/`; read-only counts and restaurant operating state; no revenue metric |
| Manager catalog | Implemented with scope limits | `/management/catalog`; category and menu-item operations; advanced ingredient/add-on writes remain in Django Admin |
| Manager table and QR administration | Implemented | `/management/tables` and `/api/v1/management/tables/` endpoint family; QR expiry, rotate, single revoke and global revoke |
| Manager Orders page/API | Not implemented | `/management/orders` remains a placeholder; no manager order-search API is registered |
| Manager Settings page/API | Not implemented | `/management/settings` remains a placeholder; no manager settings write API is registered |
| Cancellation request/review (FR-048–049) | Not implemented | no `CancellationRequest` model or API route |
| Refund lifecycle (FR-050) | Not implemented | no `Refund` model, provider refund adapter, or refund route |
| OTP SMS sending (FR-055) | Partially implemented / pending external verification | Kavenegar client exists; Docker demo defaults to `SMS_PROVIDER=console`; valid Kavenegar API key/template and live send test required |
| Delivery-attempt history (FR-057) | Not implemented as a separate domain feature | no Notification/NotificationAttempt model or independent notifications app |

## Runtime configuration observed

- Docker Compose services: PostgreSQL `17.12-alpine`, Redis `8.6.10-alpine`, Django backend, Nginx-served React frontend.
- The example environment uses frontend host port `8080`; the local environment validated on this branch mapped the frontend to `8082`. PostgreSQL host port is `5434`; Redis and backend are internal to the Compose network.
- Table session default TTL: `14400` seconds (4 hours).
- Table QR token default TTL: `2592000` seconds (30 days), controlled by `TABLE_QR_TOKEN_TTL_SECONDS`; it is independent of table-session expiry.
- Migration `tables.0002_restauranttable_qr_token_expires_at` adds the QR expiry timestamp and assigns a configured lifetime to tokens existing when the migration runs. Changing the setting later does not rewrite stored expiry timestamps.
- OTP: 6 digits, 120-second TTL, 60-second cooldown, 5 verification attempts.
- JWT: Access 10 minutes, Refresh 7 days, refresh rotation and blacklist enabled.
- The local demo uses HTTP and `DJANGO_DEBUG=True`; it is not a production deployment.

## Items that remain open

1. Manager Orders and Settings pages and their backend API contracts.
2. Broader React catalog workflows for ingredient/add-on editing and associations; those domain operations remain in Django Admin.
3. Cancellation eligibility, review authority, refund provider flow and audit history.
4. Pending-payment expiry, resource release, and reconciliation policy.
5. Real ZarinPal Sandbox transaction and Kavenegar account/template verification.
6. Production HTTPS/cookie/security settings, backups, observability, retention and deployment.
7. Trusted reverse-proxy client IP configuration for rate limiting; current views use `REMOTE_ADDR` while Nginx forwards proxy IP headers.
8. Manual camera/printed-QR end-to-end testing on a customer device; the current local browser smoke-check confirmed the manager table page, table list, QR display, and expiry timestamp, while server behavior is covered by automated tests.

## Validation boundary — 2026-12-21

The following checks were run on the `feature/management-implementation` working tree:

- `python manage.py test`: **246 tests passed**.
- `python manage.py test apps.tables.management_api.tests`: **23 tests passed**.
- `python manage.py test apps.tables apps.management`: **77 tests passed**. These targeted suites overlap with the full suite and must not be added together as unique tests.
- `python manage.py makemigrations --check --dry-run`: `No changes detected`.
- `python manage.py migrate`: applied `tables.0002_restauranttable_qr_token_expires_at`; `showmigrations tables` confirmed `0001_initial` and `0002...` as applied.
- `python manage.py spectacular --validate`: **0 errors, 1 warning**. The warning is a non-optimal enum-name collision for `staff_role`, auto-resolved as `StaffRole07eEnum`.
- Frontend `npm run lint`: passed.
- Frontend `npm run build`: passed (2356 modules transformed); Vite reported the existing non-blocking `INEFFECTIVE_DYNAMIC_IMPORT` warning for `tableService.js`.
- Docker backend and frontend images built successfully. Backend and frontend containers were recreated; Backend reported Healthy, Frontend Started, and PostgreSQL/Redis remained Healthy.
- Manual browser smoke-check: `/management/tables` opened without an error, the table list/status was visible, and the QR result/expiry display was confirmed. A phone-camera scan and physical print test were not performed in this check.

A real ZarinPal Sandbox transaction and live Kavenegar delivery were not confirmed by this report. Verify them separately with valid provider credentials before relying on those external integrations.
