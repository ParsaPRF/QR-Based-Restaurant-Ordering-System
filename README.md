# QR-Based Restaurant Ordering System

A full-stack QR-based restaurant ordering system built with React/Vite, Django REST Framework, PostgreSQL and Redis. Customers browse the public menu, identify their table by QR code or table credentials, authenticate with OTP, place orders and pay online. Kitchen and Service staff use role-based operational workflows. The manager-only React portal currently includes the dashboard, catalog, table, and staff workflows; Orders and Settings pages remain in development.

> **Project status (2026-12-21):** The MVP and local Docker Compose demo are implemented. On `feature/management-implementation`, the Manager login/dashboard, category and menu-item management, staff provisioning, and table/QR administration are implemented. QR tokens expire after 30 days by default and can be rotated or revoked per table or globally. The Orders and Settings pages remain placeholders. The current branch passed 246 Django tests, frontend lint/build, OpenAPI validation with one non-blocking enum naming warning, and Docker image/runtime checks. The local table page and QR expiry display were smoke-checked; phone-camera scanning and physical printing remain external/manual checks. This project is for local development and demonstration and is **not production-ready**.

---

## Table of Contents

- [Current implementation status](#current-implementation-status)
- [Project Development History](#project-development-history)
- [Features](#features)
- [Technology Stack](#technology-stack)
- [Run Locally with Docker Compose](#run-locally-with-docker-compose)
- [Demo Configuration](#demo-configuration)
- [Useful Docker Commands](#useful-docker-commands)
- [Running Tests](#running-tests)
- [Project Structure](#project-structure)
- [Documentation](#documentation)
- [Important Business Rules](#important-business-rules)
- [Security Notes](#security-notes)
- [License](#license)

## Current implementation status

The repository contains a working MVP and a local Docker Compose environment. The status below describes the `feature/management-implementation` branch snapshot validated on 2026-12-21; remaining manual/provider checks are called out separately.

| Area | Current status | Notes |
|---|---|---|
| Customer ordering | Implemented | Public menu, table identification, OTP authentication, cart, checkout, order history and order tracking. |
| Payments | Implemented in code; real Sandbox transaction pending | ZarinPal integration; valid provider credentials and an external Sandbox transaction are required for live verification. |
| Kitchen and Service workflows | Implemented | Role-scoped order queues and operational actions. |
| Management authentication | Implemented | `/management/login` reuses OTP and staff-profile endpoints; manager-only access is enforced in the backend. |
| Management dashboard API/UI | Implemented and validated | `GET /api/v1/management/dashboard/`; active `MANAGER` only; no revenue metric. |
| Management catalog | Implemented with scoped coverage | Category and menu-item management UI/API; advanced ingredient/add-on administration remains in Django Admin. |
| Management staff | Implemented and tested | Manager can provision and manage `KITCHEN`/`SERVICE` staff only. |
| Management tables and QR | Implemented and tested | Table UI/API, access-code reset, activation, QR download/print, 30-day default QR expiry, rotate, single revoke and global revoke. |
| Management Orders and Settings | Not implemented yet | These React routes remain placeholders and their manager APIs are not registered. |
| Production deployment | Not ready | The current Compose configuration is for local development/demo, not direct public deployment. |

Recent validation on the management implementation branch: 190 Django tests passed; frontend ESLint and Vite production build passed; Docker image checks, Django system check, migration check and OpenAPI validation passed. Live manager OTP login and the authenticated dashboard request remain part of the manual integration checklist.

<!-- BEGIN AUTO-GENERATED PROJECT HISTORY -->
## Project Development History

The graph below is generated from the repository's Git history and includes commits reachable from local branches, remote-tracking branches, and tags. It is a snapshot of the refs available locally when the generator runs.

![Git development graph](docs/assets/git-development-graph.svg)

### Development milestones

Milestones are selected from the first-parent history of `main` (mainline merges plus notable implementation commits). The list is generated automatically; descriptions follow the original commit messages.

| Date | Development milestone | Commit |
|---|---|---|
| 2026-12-03 | Initial commit | [9f5c652](https://github.com/parhamIH/QR-Based-Restaurant-Ordering-System/commit/9f5c6520debc0dfd19f95465b280b116ae342fd2) |
| 2026-12-04 | merge: add project documentation baseline | [45a70a6](https://github.com/parhamIH/QR-Based-Restaurant-Ordering-System/commit/45a70a6b172c4230f448a20c20557821f042d252) |
| 2026-12-05 | merge: integrate backend foundation | [23570e2](https://github.com/parhamIH/QR-Based-Restaurant-Ordering-System/commit/23570e2df918aa7ff82f0b2040dff8045abfa7ba) |
| 2026-12-09 | feat(auth): implement OTP and SMS services | [2c76a5a](https://github.com/parhamIH/QR-Based-Restaurant-Ordering-System/commit/2c76a5a8fe2a7564128ab95f91ed2c0002eb3e5a) |
| 2026-12-09 | feat(auth): implement OTP authentication and JWT revocation | [6c2aa1e](https://github.com/parhamIH/QR-Based-Restaurant-Ordering-System/commit/6c2aa1ed1945f84a2499147f7e925500f06161d2) |
| 2026-12-14 | merge: integrate frontend table flow | [b81bc64](https://github.com/parhamIH/QR-Based-Restaurant-Ordering-System/commit/b81bc64da97be5ce0f20e3a779dcf554f3722a55) |
| 2026-12-14 | merge: integrate checkout and payments | [eb4c5d7](https://github.com/parhamIH/QR-Based-Restaurant-Ordering-System/commit/eb4c5d7232d6746d1246b9632b2e6f190e9dc49d) |
| 2026-12-14 | merge: integrate MVP completion and Docker demo | [e28fd16](https://github.com/parhamIH/QR-Based-Restaurant-Ordering-System/commit/e28fd16da290788b17a9c714efdd9ff9e397b892) |
| 2026-12-15 | merge: integrate vegan mobile UI | [462dbcc](https://github.com/parhamIH/QR-Based-Restaurant-Ordering-System/commit/462dbcc28c2907f3332961bbe8e14e4ca9161432) |
| 2026-12-15 | merge: add table QR code generation | [017c5fc](https://github.com/parhamIH/QR-Based-Restaurant-Ordering-System/commit/017c5fc62873ce647303c29713cea5c3bb7dd1a6) |
| 2026-12-15 | merge: update QR table documentation | [6f5ddc0](https://github.com/parhamIH/QR-Based-Restaurant-Ordering-System/commit/6f5ddc0b1dd9f986ca5c3d87f338041ad8946218) |
| 2026-12-17 | fix: resolve customer session persistence - Closes #1 | [0c7c699](https://github.com/parhamIH/QR-Based-Restaurant-Ordering-System/commit/0c7c6998cbb9588c9b9e874bf375dbf84e5d4ac6) |
| 2026-12-17 | docs: align documentation with current implementation | [bd21974](https://github.com/parhamIH/QR-Based-Restaurant-Ordering-System/commit/bd21974de0e74c3fdd050f82e34d883da0a70ec4) |
| 2026-12-17 | merge: fix payment ownership CI | [022a8d5](https://github.com/parhamIH/QR-Based-Restaurant-Ordering-System/commit/022a8d579d900db104d903860a3f12a4760cdce1) |
| 2026-12-17 | merge: kitchen and service workflows | [f8f9c74](https://github.com/parhamIH/QR-Based-Restaurant-Ordering-System/commit/f8f9c7465d5babf4e24fef76a5a49d9ea799fbe0) |
| 2026-12-17 | merge: GAIA ROOTS branding and restaurant profile | [5bf788d](https://github.com/parhamIH/QR-Based-Restaurant-Ordering-System/commit/5bf788d8b08ddff6b987e86fe0a302167b8813b0) |
| 2026-12-17 | merge: GAIA ROOTS dynamic about page | [2776889](https://github.com/parhamIH/QR-Based-Restaurant-Ordering-System/commit/277688954c87a4fc37969f85ce37317021a33a23) |
| 2026-12-19 | merge: ingredient management and GAIA ROOTS catalog | [55f0f12](https://github.com/parhamIH/QR-Based-Restaurant-Ordering-System/commit/55f0f12a0d553162f122c48d297fcbfe7bdf2f88) |
| 2026-12-19 | merge: finalize API documentation and OpenAPI schema | [d25c55d](https://github.com/parhamIH/QR-Based-Restaurant-Ordering-System/commit/d25c55d0e55428bbfce1381f93718554d32bc8e5) |

### Recent activity

| Date | Commit | Change |
|---|---|---|
| 2026-12-20 | [042ba36](https://github.com/parhamIH/QR-Based-Restaurant-Ordering-System/commit/042ba36a188986fa2202927975e930d2977afb6a) | docs: add automated project history and installation guide |
| 2026-12-20 | [7b0975e](https://github.com/parhamIH/QR-Based-Restaurant-Ordering-System/commit/7b0975e5f8350719f4d054daf6f23b7021fbe51c) | docs: update project guide and URL references |
| 2026-12-20 | [e885de8](https://github.com/parhamIH/QR-Based-Restaurant-Ordering-System/commit/e885de8a5b7549ebb060d5a57c80573860a316d0) | changed UI icon |
| 2026-12-19 | [d25c55d](https://github.com/parhamIH/QR-Based-Restaurant-Ordering-System/commit/d25c55d0e55428bbfce1381f93718554d32bc8e5) | merge: finalize API documentation and OpenAPI schema |
| 2026-12-19 | [b774fe1](https://github.com/parhamIH/QR-Based-Restaurant-Ordering-System/commit/b774fe1ed844208a133a4a0e9f88e3748fa35ec7) | docs: finalize API documentation and OpenAPI schema naming |
| 2026-12-19 | [b5928ac](https://github.com/parhamIH/QR-Based-Restaurant-Ordering-System/commit/b5928ac876da47523e1dd4ee0fe5b3580528e20b) | feat(api): add OpenAPI documentation with Swagger and ReDoc |
| 2026-12-19 | [55f0f12](https://github.com/parhamIH/QR-Based-Restaurant-Ordering-System/commit/55f0f12a0d553162f122c48d297fcbfe7bdf2f88) | merge: ingredient management and GAIA ROOTS catalog |
| 2026-12-19 | [1b06872](https://github.com/parhamIH/QR-Based-Restaurant-Ordering-System/commit/1b068721ca09e26ec90dd1365ef0716841d8a57f) | feat(catalog): add Persian GAIA ROOTS seed and documentation |

To refresh this section, run `git fetch --all --prune` and then `python scripts/update_project_history.py` from the repository root. The script updates this section and the SVG only; it does not create commits or push changes.
<!-- END AUTO-GENERATED PROJECT HISTORY -->

## Features

### Customer experience

- Public menu browsing without requiring authentication.
- Table identification through QR code or manual table number and access code.
- Mobile-number authentication using one-time passwords (OTP).
- Food details include active ingredient information and optional add-ons with independent quantities.
- Cart management with optional add-ons and add-on quantities.
- Server-side price and availability validation during checkout.
- Online checkout with backend-side payment verification.
- Customer order history and order details.
- Order-item status tracking.

### Restaurant operations

- Category, menu item, ingredient, add-on and price management in the catalog domain.
- Restaurant table, access-code and QR-code management.
- Restaurant opening-hours and order-intake settings.
- Kitchen order queue and preparation workflow for `KITCHEN` staff.
- Ready-order handover workflow for `SERVICE` staff.
- Manager-only dashboard with business-day order counts, current workflow counts, active menu-item/table counts, order-intake state and operating hours.
- Dedicated manager OTP login and a role-protected `/management` route.
- The Manager portal currently supports dashboard, category/menu-item catalog operations, staff provisioning, and table/QR administration. Orders and Settings remain placeholders; advanced ingredient/add-on setup is still handled through Django Admin.

### Payment and security

- ZarinPal payment gateway integration with Sandbox support.
- Orders are released to the kitchen only after successful backend payment verification.
- OTP rate limiting backed by Redis.
- JWT-based authentication with refresh-cookie and CSRF protection.
- Revocation-aware access tokens.
- Payment amounts are recalculated by the backend; client-submitted totals are not trusted.
- Manager API authorization is enforced by the backend, not only by frontend route guards.

## Technology Stack

| Area | Technology |
|---|---|
| Frontend | React 19, Vite 8 |
| Backend | Python 3.13, Django 5.2, Django REST Framework |
| Database | PostgreSQL 17 |
| Cache and temporary data | Redis 8 |
| Web server | Nginx |
| Payment gateway | ZarinPal (Sandbox / Production configuration) |
| Containerization | Docker and Docker Compose |

## Run Locally with Docker Compose

Docker Compose is the recommended way to run the complete local demo. The frontend, backend, PostgreSQL and Redis services run as containers. You do not need Python, Node.js, PostgreSQL or Redis installed directly on the host machine; Docker Desktop and PowerShell (on Windows) are sufficient for normal operation.

### Prerequisites

- [Git](https://git-scm.com/).
- [Docker Desktop](https://www.docker.com/products/docker-desktop/) on Windows or macOS, or Docker Engine with the Docker Compose v2 plugin on Linux.
- Docker must be running and the `docker compose` command must be available.

### 1. Clone the repository

```powershell
git clone https://github.com/parhamIH/QR-Based-Restaurant-Ordering-System.git
cd QR-Based-Restaurant-Ordering-System
```

### 2. Create the Docker environment file

```powershell
Copy-Item .env.docker.example .env.docker
```

Open `.env.docker` and replace the placeholder values with unique secrets. At minimum, review:

- `DJANGO_SECRET_KEY`
- `JWT_SIGNING_KEY`
- `OTP_DIGEST_SECRET`
- `OTP_IDENTIFIER_SECRET`
- `DB_PASSWORD`

Generate five values with Python if Python is already available on the host, or use a trusted password manager:

```powershell
python -c "import secrets; [print(secrets.token_urlsafe(48)) for _ in range(5)]"
```

Keep the generated values private. Do not commit `.env.docker` or paste its secrets into issue reports or chat logs.

For the local demo OTP flow, use:

```dotenv
SMS_PROVIDER=console
```

The console provider writes the OTP to Backend logs instead of sending a real SMS. For payment testing, set `ZARINPAL_SANDBOX=True` and configure a valid `ZARINPAL_MERCHANT_ID` from your Sandbox account. Without valid Sandbox credentials, the application can start and the menu can be explored, but payment initiation will not complete successfully.

### 3. Validate the Compose configuration and start the application

Run from the repository root:

```powershell
docker compose --env-file .env.docker -f infra/docker/compose.yaml config
docker compose --env-file .env.docker -f infra/docker/compose.yaml up -d --build
```

The first build downloads the base images and the pinned Python/Node dependencies. The Backend Dockerfile installs Python dependencies with `pip`; it does not run `apt-get update` or install OS packages during the image build. The frontend image is built with the Node image and served by Nginx.

The Backend container runs Django migrations and collects static files before starting Gunicorn. Wait for the database, Redis and Backend health checks to become healthy:

```powershell
docker compose --env-file .env.docker -f infra/docker/compose.yaml ps
```

For subsequent daily starts, when the images are already built, use the faster command without `--build`:

```powershell
docker compose --env-file .env.docker -f infra/docker/compose.yaml up -d
```

### 4. Load demo data

After the Backend is healthy:

```powershell
docker compose --env-file .env.docker -f infra/docker/compose.yaml exec backend python manage.py seed_demo_data
```

The command can be run again safely. It creates or updates the demo categories, add-ons, menu items, table records and restaurant settings.

The demo data includes:

- Tables numbered **1 through 8**.
- Table access code **`123456`** for the seeded tables.
- Order intake enabled.
- A restaurant operating-hours configuration for the demo.

The seed command does not create sample customer accounts, fake orders or fake payments. Food images are not seeded; upload images through Django Admin.

### 5. Create administrator and operational accounts

Create a Django superuser:

```powershell
docker compose --env-file .env.docker -f infra/docker/compose.yaml exec backend python manage.py createsuperuser
```

Use this account for Django Admin. Operational roles are stored in `staff_role` and are separate from Django's `is_staff` and `is_superuser` flags. A manager account must be provisioned as an active user with `staff_role=MANAGER` by a trusted administrator. Customer OTP verification alone does not grant manager access. Use the Management Staff page/API to provision `KITCHEN` and `SERVICE` accounts. A `MANAGER` account must still be provisioned by a Superuser or another trusted process; the Staff page cannot create or promote Managers.

### 6. Open the application

The example environment defaults to `APP_PORT=8080`. Use the port configured in your own `.env.docker`; the working development environment used during the Management integration checks used port `8082`.

| Service | Default address (`APP_PORT=8080`) |
|---|---|
| Customer frontend | [http://localhost:8080](http://localhost:8080) |
| Manager login | [http://localhost:8080/management/login](http://localhost:8080/management/login) |
| Management dashboard | [http://localhost:8080/management](http://localhost:8080/management) |
| Management catalog | `http://localhost:8080/management/catalog` |
| Management tables | `http://localhost:8080/management/tables` |
| Management staff | `http://localhost:8080/management/staff` |
| Staff login | [http://localhost:8080/staff/login](http://localhost:8080/staff/login) |
| Kitchen orders | `http://localhost:8080/staff/orders` |
| Service handover queue | `http://localhost:8080/staff/service` |
| Django Admin | [http://localhost:8080/admin/](http://localhost:8080/admin/) |
| REST API base path | `http://localhost:8080/api/v1/` |
| PostgreSQL from the host | `127.0.0.1:5434` |

If `APP_PORT=8082`, replace `8080` with `8082` in the browser addresses. If you change the frontend origin, also review `FRONTEND_BASE_URL`, `CORS_ALLOWED_ORIGINS` and `CSRF_TRUSTED_ORIGINS` in `.env.docker`.

### 7. Test OTP login

With `SMS_PROVIDER=console`, follow Backend logs in a separate PowerShell window:

```powershell
docker compose --env-file .env.docker -f infra/docker/compose.yaml logs -f backend
```

Request an OTP in the application and read the generated code from the Backend output. Enter it in the login flow. Press `Ctrl+C` to stop following the logs; this does not stop the containers.

Manager login is available at `/management/login` and accepts only an account provisioned with the `MANAGER` role. The table access code `123456` is separate from the customer/staff login OTP.

### 8. Test the payment flow

To test checkout through ZarinPal:

1. Set `ZARINPAL_SANDBOX=True` in `.env.docker`.
2. Configure a valid `ZARINPAL_MERCHANT_ID` from your Sandbox account.
3. Make sure the restaurant is accepting orders and the current time is within its configured opening hours.
4. Open the customer frontend, identify a table, sign in with OTP, add an available menu item to the cart and proceed to checkout.
5. Complete or cancel the Sandbox payment and check the resulting order state.

The Backend verifies the payment with the provider. A browser redirect by itself is not treated as proof of payment. An order must not enter the kitchen queue unless Backend verification succeeds.

## Demo Configuration

The most relevant variables in `.env.docker` are:

| Variable | Purpose | Example/default |
|---|---|---|
| `APP_PORT` | Host port for the frontend | `8080` (the local integration environment used `8082`) |
| `DOCKER_DB_PORT` | Host port for PostgreSQL | `5434` |
| `SMS_PROVIDER` | OTP delivery provider | `console` |
| `ZARINPAL_SANDBOX` | Enables ZarinPal Sandbox mode | `True` |
| `ZARINPAL_MERCHANT_ID` | Sandbox merchant identifier | Your Sandbox merchant ID |
| `TABLE_QR_TOKEN_TTL_SECONDS` | Lifetime of newly issued/rotated table QR tokens | `2592000` (30 days) |
| `REDIS_URL` | Redis connection used by the Backend | `redis://redis:6379/0` |

The full list of settings and defaults is available in [`.env.docker.example`](.env.docker.example). The actual `.env.docker` file is local configuration and must remain untracked.

## Useful Docker Commands

Run commands from the repository root. The Compose file is `infra/docker/compose.yaml` and the environment file is `.env.docker`.

**Start all services (normal daily use; no rebuild):**

```powershell
docker compose --env-file .env.docker -f infra/docker/compose.yaml up -d
```

**Build images and start services after source/dependency changes:**

```powershell
docker compose --env-file .env.docker -f infra/docker/compose.yaml up -d --build
```

**Show service status:**

```powershell
docker compose --env-file .env.docker -f infra/docker/compose.yaml ps
```

**Follow Backend logs, including console OTP output:**

```powershell
docker compose --env-file .env.docker -f infra/docker/compose.yaml logs -f backend
```

**Follow all service logs:**

```powershell
docker compose --env-file .env.docker -f infra/docker/compose.yaml logs -f
```

**Restart only the Backend container:**

```powershell
docker compose --env-file .env.docker -f infra/docker/compose.yaml restart backend
```

**Stop containers while retaining database data and uploaded media:**

```powershell
docker compose --env-file .env.docker -f infra/docker/compose.yaml stop
```

**Start previously created containers again:**

```powershell
docker compose --env-file .env.docker -f infra/docker/compose.yaml start
```

**Stop and remove containers and the Compose network while retaining named volumes:**

```powershell
docker compose --env-file .env.docker -f infra/docker/compose.yaml down
```

> **Warning:** `down -v` permanently removes the Compose volumes, including PostgreSQL data and any uploaded media stored in volumes. Do not use it unless you intentionally want a full data reset. It is not required for normal startup or shutdown.

## Running Tests

Run the complete Django test suite inside the running Backend container:

```powershell
docker compose --env-file .env.docker -f infra/docker/compose.yaml exec backend python manage.py test --verbosity 2
```

Useful Backend checks:

```powershell
docker compose --env-file .env.docker -f infra/docker/compose.yaml exec backend python manage.py check
docker compose --env-file .env.docker -f infra/docker/compose.yaml exec backend python manage.py makemigrations --check --dry-run
docker compose --env-file .env.docker -f infra/docker/compose.yaml exec backend python manage.py spectacular --validate
```

Frontend lint and production build are run from `frontend/` on a host with Node.js 22 installed:

```powershell
cd frontend
npm ci
npm run lint
npm run build
```

Latest recorded validation on `feature/management-implementation` (2026-12-21): **246 Django tests passed**; the 23 table-management tests and 77 Tables/Management tests also passed as overlapping targeted suites. `makemigrations --check --dry-run` reported no changes; Migration `tables.0002_restauranttable_qr_token_expires_at` was applied. OpenAPI validation reported **0 errors and 1 non-blocking `staff_role` enum naming warning**. Frontend ESLint and Vite build passed (2356 modules; one existing non-blocking `INEFFECTIVE_DYNAMIC_IMPORT` warning for `tableService.js`). Backend/Frontend Docker images built; Backend was Healthy and Frontend Started after recreation. The manager tables page, table list, QR result, and expiry display were smoke-checked; camera scanning and physical printing were not performed. Rerun these checks after subsequent code changes.

## Project Structure

```text
.
├── backend/                  # Django and Django REST Framework application
│   ├── apps/                 # Business modules, including management
│   ├── config/               # Django project configuration
│   ├── Dockerfile            # Backend image; Python dependencies installed with pip
│   └── manage.py
├── frontend/                 # React and Vite application
│   ├── src/
│   │   └── features/         # Customer, staff and management features
│   ├── Dockerfile
│   └── nginx.conf
├── infra/
│   └── docker/
│       └── compose.yaml      # PostgreSQL, Redis, Backend and Frontend services
├── docs/                     # Requirements, architecture, modeling and runbooks
├── scripts/                  # Repository maintenance and documentation scripts
├── .env.docker.example       # Example local Docker configuration
├── README.md
└── README.fa.md
```

## Documentation

The documentation is organized as a reading path: understand the product first, then its requirements, architecture, data model, runtime flows, decisions, and finally the operational runbooks. The maintained language-specific files use `.en.md` and `.fa.md` suffixes.

**Documentation indexes:** [English index](docs/README.md) · [فهرست فارسی](docs/README.fa.md)

### Recommended reading order

1. **Product and scope** — [Project Overview](docs/01-project/overview.en.md), [Scope and MVP](docs/01-project/scope-and-mvp.en.md), and [Glossary](docs/01-project/glossary.en.md).
2. **Requirements and implementation status** — [Requirements Index](docs/02-requirements/README.en.md), [Functional Requirements](docs/02-requirements/functional-requirements.en.md), [Business Rules](docs/02-requirements/business-rules.en.md), [Non-Functional Requirements](docs/02-requirements/non-functional-requirements.en.md), [Use Cases](docs/02-requirements/use-cases.en.md), and [Implementation Status](docs/02-requirements/implementation-status.en.md).
3. **Architecture** — [Architecture Overview](docs/04-architecture/architecture-overview.en.md), [Module Decomposition](docs/04-architecture/module-decomposition.en.md), [Project Structure](docs/04-architecture/project-structure.en.md), [Technology Decisions](docs/04-architecture/technology-decisions.en.md), [Backend Configuration](docs/04-architecture/backend-configuration.en.md), and [User Model](docs/04-architecture/user-model.en.md).
4. **Domain and data modeling** — [Domain Model](docs/05-modeling/domain-model.en.md), [ERD](docs/05-modeling/erd.en.md), [Class Diagrams](docs/05-modeling/class-diagrams.en.md), [Diagram Catalog](docs/05-modeling/diagram-catalog.en.md), [Catalog Class Design](docs/05-modeling/catalog-class-design.en.md), [Customer Access](docs/05-modeling/customer-access-class-design.en.md), [Orders](docs/05-modeling/orders-class-design.en.md), [Payments](docs/05-modeling/payments-class-design.en.md), [Tables and Settings](docs/05-modeling/tables-settings-class-design.en.md), [Staff Access](docs/05-modeling/staff-access-class-design.en.md), [Management Class Design](docs/05-modeling/management-class-design.en.md), and [Ingredient / Add-on Model (Persian)](docs/05-domain-model/catalog-ingredients-and-addons.fa.md).
5. **System design and API flows** — [System Workflows](docs/06-system-design/workflows.en.md), [Component Diagrams](docs/06-system-design/component-diagrams.en.md), [Management Panel Design](docs/06-system-design/management-panel-design.en.md), and [API Outline / OpenAPI Reference](docs/06-system-design/api-outline.en.md).
6. **Architecture decisions** — [ADR Index](docs/07-decisions/README.en.md), followed by [ADR 0001](docs/07-decisions/0001-modular-monolith.en.md), [0002](docs/07-decisions/0002-react-django-postgresql.en.md), [0003](docs/07-decisions/0003-payment-before-kitchen.en.md), [0004](docs/07-decisions/0004-polling-for-order-status.en.md), [0005](docs/07-decisions/0005-customer-account-otp.en.md), [0006](docs/07-decisions/0006-toman-money-unit-and-gateway-adapter.en.md), [0007](docs/07-decisions/0007-custom-user-model.en.md), and [0008](docs/07-decisions/0008-redis-for-otp-and-rate-limiting.en.md), and [0009](docs/07-decisions/0009-management-interface-and-backend-boundaries.en.md).
7. **Operations and development** — [Docker Strategy](docs/08-operations/docker-strategy.en.md), [Docker Demo Runbook (Persian)](docs/08-operations/docker-demo-runbook.fa.md), [MVP Demo Runbook (Persian)](docs/08-operations/mvp-demo-runbook.fa.md), [Table QR Runbook](docs/08-operations/table-qr-admin-runbook.en.md), [Catalog Admin Guide (Persian)](docs/08-operations/catalog-admin-guide.fa.md), [CI Runbook](docs/08-operations/ci-runbook.en.md), [Git Workflow](docs/08-operations/git-workflow.en.md), [Versioning](docs/08-operations/versioning.en.md), and [GAIA ROOTS Seed Guide (Persian)](docs/08-operations/gaia-roots-seed.fa.md).

### Runtime URL references

- [Backend API and Admin URLs](backend/VALID_URLS.md) — registered Django endpoints, methods, permissions and purpose.
- [Frontend Routes](frontend/VALID_URLS.md) — customer, staff and Management routes, including implemented manager login, dashboard, catalog, tables and staff pages; Orders and Settings remain placeholders.

### Interactive API documentation (development only)

The Backend generates an OpenAPI schema and provides Swagger UI and ReDoc when `DJANGO_DEBUG=True`:

- OpenAPI schema: `/api/schema/`
- Swagger UI: `/api/docs/`
- ReDoc: `/api/redoc/`

For the default Docker demo port, open `http://localhost:8080/api/docs/` or `http://localhost:8080/api/redoc/`. Replace `8080` with the value of `APP_PORT` when using a different host port. These routes are registered only in Django debug mode and are not available when `DJANGO_DEBUG=False`.

## Important Business Rules

- Browsing the menu is public; placing an order requires a verified customer mobile number.
- A table QR code identifies the table associated with an order.
- The backend recalculates prices and validates item availability during checkout.
- Payment must be verified by the backend before an order is released to the kitchen.
- Preparation status is tracked per `OrderItem`.
- Food and add-on names and prices are snapshotted into order items to preserve historical order details.
- All application money values use Toman; conversion to the payment provider's required unit is handled at the payment boundary.
- Cancellation approval and refund completion are separate operations.

## Security Notes

- The Docker Compose configuration is intended for local demo use over HTTP, not for direct public deployment.
- The demo environment uses `DJANGO_DEBUG=True`; do not expose it to the public internet.
- Use unique secrets and a strong database password. Never commit `.env.docker`.
- Production deployment requires HTTPS, production-safe cookie settings, `DJANGO_DEBUG=False`, trusted host/origin configuration, and a public payment callback URL.
- Configure production SMS and payment credentials separately; never reuse demo credentials.

## License

See the [LICENSE](LICENSE) file.
