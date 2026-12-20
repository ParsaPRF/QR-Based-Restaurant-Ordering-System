# QR-Based Restaurant Ordering System — Documentation

This documentation describes the product requirements, current implementation, architecture, domain models, API routes, decisions, and local operations.

> **Implementation snapshot:** 2026-12-20, based on `main` at `1cefa35`. The current baseline includes public menu and ingredient details, customer OTP, QR/manual table identification, Checkout and ZarinPal verification, Kitchen preparation, Service handover, operational staff roles, and development-only OpenAPI/Swagger/ReDoc routes. The React management routes remain placeholders; administration is handled through Django Admin. The repository is a local MVP/demo, not a production-ready deployment.

[فارسی](README.fa.md)

## Start here

| Document | Purpose |
|---|---|
| [Project overview](01-project/overview.en.md) | Problem, actors, and product goals |
| [Scope and MVP](01-project/scope-and-mvp.en.md) | Included and excluded product scope |
| [Implementation status](02-requirements/implementation-status.en.md) | Implemented, partial, missing, and externally unverified capabilities |
| [Requirements](02-requirements/README.en.md) | FR/BR/NFR reference |
| [Architecture overview](04-architecture/architecture-overview.en.md) | Current components and boundaries |
| [API outline and OpenAPI reference](06-system-design/api-outline.en.md) | Runtime routes and generated Swagger UI/ReDoc endpoints (DEBUG only) |
| [Ingredients and add-ons domain model](05-domain-model/catalog-ingredients-and-addons.en.md) | Ingredient composition, menu-item associations, add-ons, and public API shape |
| [Management panel design](06-system-design/management-panel-design.en.md) | Frontend boundary, management APIs, roles, and target pages |
| [Management class design](05-modeling/management-class-design.en.md) | Proposed dashboard classes and Domain boundaries |
| [Docker Strategy](08-operations/docker-strategy.en.md) | Local services and their operational behavior |
| [MVP demo scenario (Persian)](08-operations/mvp-demo-runbook.fa.md) | Staff-role setup and customer-to-handover demo walkthrough |
| [Git workflow](08-operations/git-workflow.en.md) | Branching, validation, and commits |
| [CI runbook](08-operations/ci-runbook.en.md) | Automated backend and frontend checks |

## Current implementation summary

| Area | State |
|---|---|
| Identity / Customer Auth | Implemented: custom User, OTP, Redis rate limiting, JWT refresh cookie, CSRF, revocation |
| Catalog | Implemented: public menu API, active ingredient details, add-ons, and image upload through Django Admin |
| Tables | Implemented: QR/manual verification, TableSession, attach customer, expiry/revocation |
| Restaurant Settings | Implemented: singleton settings and shared hours; overnight schedules rejected |
| Orders | Implemented: Checkout, idempotency, snapshots, Kitchen/Service workflow, delivery, and OrderActivity |
| Payments | Implemented: Payment/PaymentAttempt, ZarinPal request and server-side Verify |
| Staff Access | Operational roles implemented: CUSTOMER/KITCHEN/SERVICE/MANAGER with server-side permissions; accounts managed through Django Admin |
| Notifications | Partial: SMS sending service used by Customer Auth; no separate notification-history app |
| Cancellation / Refund | Not implemented |
| React management UI | Placeholder; use Django Admin |

See the [implementation status matrix](02-requirements/implementation-status.en.md) before treating a designed feature as available.

## Language convention

- `.en.md`: English document.
- `.fa.md`: Persian document.
- Unsuffixed legacy documents are retained only where they are still referenced; language-specific files are the maintained versions. Do not edit a legacy copy independently.

## Important constraints

- The API base path is `/api/v1/`.
- Internal monetary values use whole Toman amounts and Decimal.
- An order becomes visible in the kitchen only after payment verification succeeds.
- The Docker demo uses HTTP and `DJANGO_DEBUG=True`; it must not be exposed publicly.
- The generated OpenAPI schema (/api/schema/), Swagger UI (/api/docs/), and ReDoc (/api/redoc/) routes are registered only when DJANGO_DEBUG=True.
- Cancellation/refund and automated pending-payment expiry are design/future work, not current runtime capabilities.
