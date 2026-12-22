# Implementation Status - Current Snapshot

**Reference:** `main@5876477`, 2026-12-22.
**Authoritative detailed matrix:** [Persian implementation status](implementation-status.fa.md).

## Implemented

- Customer OTP authentication, CSRF, JWT refresh/revocation and table sessions.
- Public menu, categories, menu items, ingredients display and per-menu-item AddOn configuration.
- QR/manual table entry, QR rotation/revocation, table activation and manager table administration.
- Checkout with backend pricing, idempotency and payment ownership checks.
- ZarinPal request/callback adapter with server-side verification before kitchen visibility.
- Customer order history/details; Kitchen item workflow; Service delivery workflow.
- Manager login, dashboard, Catalog and AddOn management, Staff provisioning, Tables/QR and Restaurant Settings.
- OpenAPI/Swagger/ReDoc registration in Debug; Docker Compose demo deployment.

## Not implemented or incomplete

- Manager Orders page and manager order-search API.
- Full Ingredient CRUD in the React Management UI (Django Admin remains the current management path).
- Cancellation request and Refund lifecycle.
- Automatic pending-payment expiration/reconciliation.
- Independent notification history/retry system.
- Full customer account portal, loyalty and advanced profile features.
- Production HTTPS, backup/restore drills, monitoring/alerting and operational retention policy.

## Last reported validation on `5876477`

| Check | Last reported result |
|---|---|
| Backend tests | 261 tests passed |
| `makemigrations --check --dry-run` | No changes detected |
| `spectacular --validate` | 0 errors; 1 non-blocking enum naming warning |
| Frontend lint | Passed |
| Frontend build | Passed with non-blocking dynamic-import warning |
| Docker build / Compose | Build completed; Backend, DB and Redis healthy; Frontend started |

These are user-reported results from the last local run. Opening the source archive did not rerun these tests. Full manual UI QA, real Kavenegar/ZarinPal sandbox verification and Production hardening remain outstanding.
