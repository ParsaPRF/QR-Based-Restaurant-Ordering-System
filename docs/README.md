# QR-Based Restaurant Ordering System

A QR-based ordering and order-management system for restaurants. Customers scan a table QR code, browse the menu, authenticate with their mobile number, place an order, and complete payment before the order is released to the kitchen.

> **Project status:** Backend foundations for Identity/Customer Auth, Catalog, and Tables are implemented and covered by tests. The frontend foundation and cart are implemented. Orders, Payments, staff workflows, and end-to-end integration remain outstanding. This is an MVP under active development, not a production-ready release.

[فارسی](README.fa.md)

---

## Table of Contents

- [Project Overview](#project-overview)
- [Goals](#goals)
- [MVP Scope](#mvp-scope)
- [Main User Flows](#main-user-flows)
- [Architecture](#architecture)
- [Technology Stack](#technology-stack)
- [Repository Structure](#repository-structure)
- [Documentation](#documentation)
- [Key Domain Rules](#key-domain-rules)
- [Development Status](#development-status)
- [Getting Started](#getting-started)
- [Contribution and Git Workflow](#contribution-and-git-workflow)

## Project Overview

The system is designed for dine-in restaurants that want customers to order directly from their tables without requiring a waiter to enter the order. Each table has a permanent QR code. Scanning the code opens the restaurant menu and identifies the table associated with the session.

Customers can browse the menu without signing in. A verified mobile number is required to place an order. The system maintains a customer account so that customers can access their order history.

The central business constraint is that **a customer’s payment must be verified by the backend before the order becomes visible to the kitchen**.

## Goals

- Make the restaurant menu accessible through a table-specific QR code.
- Allow customers to create and pay for orders from their own devices.
- Keep payment verification on the backend and prevent unpaid orders from entering the kitchen workflow.
- Let kitchen staff manage preparation progress at the order-item level.
- Give managers control over the menu, tables, orders, and restaurant operating settings.
- Keep the initial system simple enough to deliver as a modular monolith.

## MVP Scope

### Included in the MVP

- Permanent QR code for each restaurant table.
- Public menu browsing and food details.
- Customer authentication through mobile OTP, with a persistent customer account.
- Cart management, including optional add-ons and quantities of add-ons.
- Server-side price and availability validation during checkout.
- Independent orders: a new checkout creates a new order rather than appending to an existing one.
- Online payment with backend-side payment verification.
- Kitchen visibility only after successful payment verification.
- Per-item preparation status and customer-facing order tracking.
- Manager functions for categories, foods, prices, availability, tables, QR codes, orders, and restaurant settings.
- Customer cancellation requests reviewed by authorized staff; refund handling is a separate process.
- One common opening-hours window and a setting to enable or pause new orders.
- Customer order history.

### Out of scope for the MVP

- Home delivery.
- Table reservations.
- Loyalty and points programs.
- Waiter ordering application or waiter panel.
- Inventory, supplier, and procurement management.
- Real-time WebSocket updates and sound alerts; the initial status-tracking approach is REST-based polling.
- Partial refunds.

## Main User Flows

### Customer

1. Scan the QR code attached to a table.
2. Browse the menu and view food details.
3. Add food and optional add-ons to the cart.
4. Verify a mobile number using an OTP when ordering.
5. Submit checkout; the backend recalculates prices and validates availability.
6. Complete payment through the payment provider.
7. The backend verifies the payment and releases the order to the kitchen.
8. Track each order item until it is ready for collection.
9. View previous orders and request cancellation where applicable.

### Kitchen staff

1. Sign in to the staff interface.
2. View orders that have passed payment verification.
3. Review item quantities and customer instructions.
4. Update preparation status for each order item.

### Manager

1. Manage categories, foods, prices, and availability.
2. Manage restaurant tables and their QR codes.
3. Review orders and cancellation requests.
4. Configure common operating hours and enable or pause new orders.

## Architecture

The selected architecture is a **Modular Monolith**. The frontend and backend are separate applications; the backend is organized into modules with clear ownership of domain data and business rules.

```mermaid
flowchart LR
    Customer[Customer Browser] --> Frontend[React + Vite]
    Staff[Staff Browser] --> Frontend
    Frontend -->|REST / JSON over HTTPS| API[Django REST Framework]
    API --> DB[(PostgreSQL)]
    API --> SMS[SMS Provider]
    API --> Payment[Payment Provider]
```

The backend is organized around these responsibilities; implementation status varies by module:

- **Identity / Customer Auth:** customer identity, OTP authentication, access tokens, refresh-cookie handling, and token revocation — implemented.
- **Catalog:** public category and food APIs — implemented.
- **Tables:** table identification, QR/manual verification, and table sessions — implemented.
- **Staff Access:** staff users, roles, and permissions — planned.
- **Restaurant Settings:** operating hours and order-intake controls — planned.
- **Orders:** orders, order items, item statuses, cancellation requests, and status history — planned.
- **Payments:** payments, payment attempts, and refunds — planned.
- **Notifications:** SMS delivery integration for customer OTP — implemented in the current customer-auth flow; broader notification workflows remain future work.

Checkout is an application workflow that coordinates the relevant modules. It is not planned as a separate domain module in the MVP.

## Technology Stack

| Area | Selected technology / approach |
|---|---|
| Frontend | React + Vite |
| Backend | Python, Django, Django REST Framework |
| Database | PostgreSQL |
| API | REST, JSON, HTTPS |
| Frontend server-state management | TanStack Query (planned) |
| Architecture | Modular Monolith |
| Development environment | Docker Compose (local infrastructure configuration present) |
| Customer authentication | Mobile OTP with a persistent customer account |
| Payment integration | Provider adapter; provider selection and provider-specific details remain open |
| Order status updates | REST polling for the MVP |
| Internal money unit | Toman |

### Money and payment conventions

- All monetary values inside the application and database use **Toman** as the reference unit.
- Monetary values use decimal/integer-safe representations; floating-point types must not be used for money.
- API monetary values are represented as decimal strings and identify their unit explicitly (for example, `"currency": "TOMAN"`).
- The backend calculates the payable total; client-submitted totals are never trusted.
- Conversion to another provider unit, such as Rial when required, belongs inside the payment-provider adapter.
- The payment provider has not yet been selected. Its request, callback, signature, verification, and refund details must be implemented against that provider’s official documentation.

## Repository Structure

```text
.
├── backend/       # Django / DRF application (implementation area)
├── frontend/      # React application (implementation area)
├── infra/         # Local infrastructure and deployment-related files
├── scripts/       # Development and maintenance scripts
├── tests/         # Automated tests
├── docs/          # Project, requirements, architecture, modeling, and operations docs
├── README.md      # Main English project page
└── README.fa.md   # Persian project page
```

The documentation is maintained in Persian and English. For most documents, the language suffix is used:

- `*.fa.md` — Persian.
- `*.en.md` — English.

## Documentation

Start with these documents:

| Topic | English | فارسی |
|---|---|---|
| Project overview | [Overview](docs/01-project/overview.en.md) | [معرفی پروژه](docs/01-project/overview.fa.md) |
| MVP scope | [Scope and MVP](docs/01-project/scope-and-mvp.en.md) | [محدوده و MVP](docs/01-project/scope-and-mvp.fa.md) |
| Functional requirements | [Functional Requirements](docs/02-requirements/functional-requirements.en.md) | [نیازمندی‌های کارکردی](docs/02-requirements/functional-requirements.fa.md) |
| Business rules | [Business Rules](docs/02-requirements/business-rules.en.md) | [قواعد کسب‌وکار](docs/02-requirements/business-rules.fa.md) |
| Non-functional requirements | [Non-functional Requirements](docs/02-requirements/non-functional-requirements.en.md) | [نیازمندی‌های غیرکارکردی](docs/02-requirements/non-functional-requirements.fa.md) |
| Architecture | [Architecture Overview](docs/04-architecture/architecture-overview.en.md) | [نمای کلی معماری](docs/04-architecture/architecture-overview.fa.md) |
| Domain model | [Domain Model](docs/05-modeling/domain-model.en.md) | [مدل دامنه](docs/05-modeling/domain-model.fa.md) |
| ERD | [Entity Relationship Diagram](docs/05-modeling/erd.en.md) | [نمودار ERD](docs/05-modeling/erd.fa.md) |
| API design | [API Outline](docs/06-system-design/api-outline.en.md) | [طرح اولیه API](docs/06-system-design/api-outline.fa.md) |
| Money and gateway design | [Money and Gateway Design](docs/05-modeling/money-and-gateway-design.en.md) | [طراحی مبلغ و درگاه](docs/05-modeling/money-and-gateway-design.fa.md) |
| Architecture decisions | [ADR index](docs/07-decisions/README.en.md) | [فهرست تصمیم‌ها](docs/07-decisions/README.fa.md) |

See the [documentation index](docs/README.md) for the full documentation structure.

<!-- BEGIN: table-qr-admin-readme-en -->
## Table QR Administration

Table QR codes are generated and rotated from Django Admin. The action requires exactly one selected table and returns a PNG preview with a download link. Rotation invalidates the previous QR token. Follow the [Table QR Admin Runbook](08-operations/table-qr-admin-runbook.en.md) before printing or replacing table codes.
<!-- END: table-qr-admin-readme-en -->

## Key Domain Rules

- A table QR code identifies the table; menu browsing is public.
- A verified mobile number and an active table session attached to that customer are required before placing an order.
- A customer can have multiple independent orders.
- Every order has one payment record; payment retries are recorded as separate payment attempts.
- Payment success must be verified on the backend before an order is released to the kitchen.
- Preparation status belongs to each `OrderItem`, not only to the whole order.
- Food and add-on names and prices are snapshotted into order items so later catalog changes do not rewrite historical orders.
- All add-ons are optional in the current MVP design; an add-on can be selected with a quantity greater than one.
- Cancellation approval and refund completion are separate processes.
- `READY` means the items are ready for collection; it does not by itself mean they have been handed over.
- New orders are accepted only while the restaurant is within its configured operating hours and order intake is enabled.
- QR tokens, manual access codes, and table-session tokens are not stored in raw form; their stored representations are digests or password hashes.

## Development Status

| Area | Status |
|---|---|
| Identity / Customer Auth | Implemented; OTP, JWT access tokens, refresh-cookie rotation, and revocation are covered by backend tests |
| Public Catalog | Implemented; public category and food APIs are available |
| Tables | Implemented; QR/manual verification and TableSession lifecycle are covered by 33 tests |
| Backend tests | Existing Identity, Customer Auth, Catalog, and Tables test suite passed together (107 tests in the latest recorded run) |
| Frontend foundation and cart | Implemented; lint and production build passed |
| Frontend API integration | In progress |
| Orders and Checkout | Not implemented yet |
| Payments and refunds | Not implemented yet |
| Staff / kitchen workflows | Not implemented yet |
| End-to-end testing | Not completed |
| Local infrastructure | Docker Compose configuration is present for local development; production deployment remains outstanding |

## Getting Started

The repository contains runnable backend and frontend foundations, but the complete MVP is not yet available. Orders, Payments, staff workflows, and end-to-end integration are still outstanding.

For local infrastructure, use `infra/docker/compose.yaml` and the environment-variable template in the repository. Follow `docs/08-operations/docker-strategy.en.md` for the Docker workflow. Backend and frontend commands should be run from their respective project directories. Do not treat the current state as a production-ready release.

## Contribution and Git Workflow

The project uses feature-oriented branches. The documentation branch and feature branches are kept separate so that design changes and implementation work can be reviewed independently.

Suggested branch prefixes:

- `docs/` — documentation and design changes.
- `feature/` — new functionality.
- `fix/` — bug fixes.
- `refactor/` — code restructuring without intended behavior changes.
- `test/` — test-related work.
- `chore/` — maintenance and tooling.

See the [Git workflow guide](docs/08-operations/git-workflow.en.md) before creating or merging project branches.

## License

See the [`LICENSE`](LICENSE) file in the repository root.
