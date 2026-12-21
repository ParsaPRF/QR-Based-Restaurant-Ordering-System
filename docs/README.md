# QR-Based Restaurant Ordering System — Documentation

This documentation describes the product requirements, current implementation, architecture, domain models, API routes, decisions, and local operations.

> **Implementation snapshot:** 2026-12-21, based on the `feature/management-implementation` branch contents. The current snapshot includes the customer ordering flow, role-scoped Kitchen/Service workflows, the Manager dashboard, category/menu-item Management, staff provisioning, table administration, and expiring/revocable QR tokens. The React Management Orders and Settings pages remain placeholders. The repository is a local MVP/demo, not a production-ready deployment.

[فارسی](README.fa.md)

## Start here

| Document | Purpose |
|---|---|
| [Project overview](01-project/overview.en.md) | Problem, actors, and product goals |
| [Scope and MVP](01-project/scope-and-mvp.en.md) | Included and excluded product scope |
| [Implementation status](02-requirements/implementation-status.en.md) | Implemented, partial, missing, and externally unverified capabilities and latest validation evidence |
| [Requirements](02-requirements/README.en.md) | FR/BR/NFR reference |
| [Architecture overview](04-architecture/architecture-overview.en.md) | Current components and boundaries |
| [Backend configuration](04-architecture/backend-configuration.en.md) | Environment variables, runtime settings, and token/session lifetimes |
| [API outline and OpenAPI reference](06-system-design/api-outline.en.md) | Runtime routes and generated Swagger UI/ReDoc endpoints (DEBUG only) |
| [Ingredients and add-ons domain model](05-domain-model/catalog-ingredients-and-addons.en.md) | Ingredient composition, menu-item associations, add-ons, and public API shape |
| [Management panel design](06-system-design/management-panel-design.en.md) | Implemented Manager pages, security boundaries, and remaining scope |
| [Management class design](05-modeling/management-class-design.en.md) | Dashboard classes and Domain boundaries |
| [Docker Strategy](08-operations/docker-strategy.en.md) | Local services and their operational behavior |
| [Table and QR Management Runbook](08-operations/table-qr-admin-runbook.en.md) | Manager UI, QR expiry, rotation, single/global revocation, and operational safety |
| [MVP demo scenario (Persian)](08-operations/mvp-demo-runbook.fa.md) | Staff-role setup and customer-to-handover demo walkthrough |
| [Git workflow](08-operations/git-workflow.en.md) | Branching, validation, and commits |
| [CI runbook](08-operations/ci-runbook.en.md) | Automated backend and frontend checks |

## Current implementation summary

| Area | State |
|---|---|
| Identity / Customer Auth | Implemented: custom User, OTP, Redis rate limiting, JWT refresh cookie, CSRF, revocation |
| Catalog | Implemented: public menu/ingredient details; Manager API/UI covers categories and menu items; advanced ingredient/add-on writes remain in Django Admin |
| Tables | Implemented: QR/manual verification, TableSession, manager table UI/API, 30-day default QR expiry, rotation, single/global revocation |
| Restaurant Settings | Implemented in the customer-facing/domain model: singleton settings and shared hours; manager editing page/API remains future work; overnight schedules rejected |
| Orders | Implemented: Checkout, idempotency, snapshots, Kitchen/Service workflow, delivery, and OrderActivity |
| Payments | Implemented in code: Payment/PaymentAttempt, ZarinPal request and server-side Verify; real Sandbox transaction remains externally unverified |
| Staff Access | Implemented: operational roles and manager-only staff provisioning for `KITCHEN`/`SERVICE`; Manager identity must be trusted/pre-provisioned |
| Manager portal | Partially implemented: login, dashboard, catalog, tables, and staff; Orders and Settings pages are placeholders |
| Notifications | Partial: SMS sending service used by Customer Auth; no separate notification-history app |
| Cancellation / Refund | Not implemented |

See the [implementation status matrix](02-requirements/implementation-status.en.md) before treating a designed feature as available.

## Language convention

- `.en.md`: English document.
- `.fa.md`: Persian document.
- Unsuffixed legacy documents are retained only where they are still referenced; language-specific files are the maintained versions. Do not edit a legacy copy independently.

## Important constraints

- The API base path is `/api/v1/`.
- Internal monetary values use whole Toman amounts and Decimal.
- An order becomes visible in the kitchen only after payment verification succeeds.
- A QR token expires after 30 days by default; `TABLE_QR_TOKEN_TTL_SECONDS` controls newly issued/rotated tokens and is independent of `TABLE_SESSION_TTL_SECONDS`.
- Revoking or rotating a QR does not revoke an already active table session; deactivating the table does.
- The Docker demo uses HTTP and `DJANGO_DEBUG=True`; it must not be exposed publicly.
- The generated OpenAPI schema (/api/schema/), Swagger UI (/api/docs/), and ReDoc (/api/redoc/) routes are registered only when `DJANGO_DEBUG=True`.
- Cancellation/refund and automated pending-payment expiry are design/future work, not current runtime capabilities.
