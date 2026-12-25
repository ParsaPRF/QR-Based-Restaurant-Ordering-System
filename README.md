# QR-Based Restaurant Ordering System

A full-stack QR-based restaurant ordering system built with React/Vite, Django REST Framework, PostgreSQL and Redis. Customers browse a public menu, identify their table through QR or manual credentials, authenticate with OTP, place an order and pay. Kitchen and Service staff use role-scoped workflows, while Managers use a separate React portal.

> **Current snapshot:** `main@5876477` — 2026-12-22. The current MVP includes customer ordering, OTP authentication, table sessions, checkout/payment verification, Kitchen and Service operations, and a Manager portal for Dashboard, Catalog/AddOns, Staff, Tables/QR and Restaurant Settings. It is a portfolio/MVP candidate, not production-ready.

## Product capabilities

- Public menu, categories, item details, ingredients display and per-item AddOn options.
- QR/manual table identification, hashed access credentials and expiring QR tokens.
- OTP authentication, JWT access tokens, HttpOnly refresh cookie, CSRF and session revocation.
- Server-validated checkout, idempotency, payment ownership checks and server-side payment verification before Kitchen visibility.
- Kitchen item preparation and Service delivery workflows.
- Manager portal for menu/catalog, AddOns, staff, tables/QR and restaurant settings.

## Roles and routes

| Role | Main UI | Responsibility |
|---|---|---|
| `CUSTOMER` | `/`, `/cart`, `/checkout`, `/orders` | Browse, order, pay and view own orders |
| `KITCHEN` | `/staff/orders` | Prepare paid orders and update item status |
| `SERVICE` | `/staff/service` | View ready orders and record handover |
| `MANAGER` | `/management` | Manage catalog, AddOns, staff, tables/QR and restaurant settings |

## Technology

- Backend: Python 3.13, Django 5.2, Django REST Framework, Gunicorn.
- Frontend: React 19, React Router and Vite 8.
- Data and temporary state: PostgreSQL 17 and Redis 8.
- Local container runtime: Docker Compose; Nginx serves the Frontend and proxies API traffic to Django.
- API schema: drf-spectacular, Swagger UI and ReDoc in Debug mode.

## Run with Docker Compose

From the repository root in PowerShell:

```powershell
Copy-Item .env.docker.example .env.docker
# Edit .env.docker and replace all REPLACE_* secrets.
docker compose --env-file .env.docker -f infra/docker/compose.yaml config
docker compose --env-file .env.docker -f infra/docker/compose.yaml up -d --build
docker compose --env-file .env.docker -f infra/docker/compose.yaml ps
```

Seed demo records after the Backend is healthy:

```powershell
docker compose --env-file .env.docker -f infra/docker/compose.yaml exec backend python manage.py seed_demo_data
```

The default host port in `.env.docker.example` is `8080`; set `APP_PORT` to another free port (for example `8082`) and align `FRONTEND_BASE_URL`, `CORS_ALLOWED_ORIGINS` and `CSRF_TRUSTED_ORIGINS` when changing it. The Compose demo uses `SMS_PROVIDER=console`; OTP is written to Backend logs instead of being sent as a real SMS.

## Run directly without Docker

The direct development path requires Python 3.13, Node.js 22, PostgreSQL and Redis installed on the host. The full PowerShell guide is [Local development without Docker](docs/08-operations/local-development-runbook.fa.md).

## Tests and current validation

Last user-reported validation on `main@5876477`:

| Check | Result |
|---|---|
| `python manage.py test` | 261 tests passed |
| `python manage.py makemigrations --check --dry-run` | No changes detected |
| `python manage.py spectacular --validate` | 0 errors; 1 non-blocking enum naming warning |
| `npm run lint` | Passed |
| `npm run build` | Passed with a non-blocking dynamic-import warning |
| Docker Build / Compose | Build completed; Backend, DB and Redis healthy; Frontend started |

These are recorded results from the user's latest local run; opening the source archive did not rerun them. Manual browser QA, real Kavenegar/ZarinPal verification and Production hardening remain outstanding.

## API documentation

With `DJANGO_DEBUG=True`:

- OpenAPI schema: `http://localhost:<APP_PORT>/api/schema/`
- Swagger UI: `http://localhost:<APP_PORT>/api/docs/`
- ReDoc: `http://localhost:<APP_PORT>/api/redoc/`

These endpoints are registered only in Debug mode. The authoritative runtime route catalogues are [Backend Valid URLs](backend/VALID_URLS.md) and [Frontend Valid URLs](frontend/VALID_URLS.md).

## Documentation and Portfolio

Start with the product and implementation overview, then follow the technical handbook:

- [Persian product presentation and university script](docs/10-portfolio/product-presentation.fa.md)
- [Persian technical handbook](docs/10-portfolio/technical-handbook.fa.md)
- [Persian development history](docs/10-portfolio/development-history.fa.md)
- [Persian documentation index](docs/README.fa.md)
- [English documentation index](docs/README.md)
- [Product Presentation PDF](docs/10-portfolio/pdf/QR_Restaurant_Product_Presentation_FA.pdf)
- [Technical Handbook PDF](docs/10-portfolio/pdf/QR_Restaurant_Technical_Handbook_FA.pdf)

## Production limitations

The current Compose configuration is for local HTTP demo use. Before public deployment, configure HTTPS/TLS, `DJANGO_DEBUG=False`, secure cookies, trusted hosts/origins, secrets management, database backup/restore drills, monitoring and retention policies. Verify Kavenegar and ZarinPal in their permitted external environments. Manager order search, full Ingredient CRUD in the React portal, cancellation/refund workflows and automatic pending-payment reconciliation are not implemented in this snapshot.

For the detailed setup, role-specific route inventory, authentication flow, View reference, test notes and troubleshooting, start at [docs/README.fa.md](docs/README.fa.md).

## License

This project is licensed under the [MIT License](LICENSE).

### Terminal ordering demo

Build the customer frontend with `VITE_TERMINAL_DEMO=true npm run build` in place of the menu-only flag. This includes table identification, customer login, checkout and order history. Checkout saves a pending order. It does not initiate payment or send food to the kitchen.

Use an isolated demo environment with a dedicated Redis instance, a test table and ordering enabled during restaurant hours. Set `SMS_PROVIDER=terminal_demo` only in this environment. Only the fictional customer number `+12025550123` is supported. Never use this account for real customer data or staff privileges. Keep Django debug off. The service expects an operator-only FIFO at `/run/qr-demo-code` with write access for the backend and read access for the demo operator. Start the reader before requesting a code. The request fails if the reader is absent. Do not redirect the reader to logs.

When using Gunicorn on a private Unix socket, enable `TRUST_UNIX_PROXY=1` only if the proxy always overwrites X-Real-IP with the direct client address. Serve the customer routes through the SPA fallback and proxy only the required customer API paths over HTTPS.
