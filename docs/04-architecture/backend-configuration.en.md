# Backend Configuration — Current State

## Runtime and dependencies

| Layer | Current value |
|---|---|
| Python | 3.13 (`python:3.13-slim` in Dockerfile) |
| Django | 5.2.20 |
| Django REST Framework | 3.18.3 |
| PostgreSQL adapter | psycopg 3.3.9 |
| PostgreSQL image | `postgres:17.12-alpine` |
| Redis client / image | redis-py 8.2.0 / `redis:8.6.10-alpine` |
| Auth | SimpleJWT 5.5.1 + custom revocation-aware authentication |
| SMS SDK | Kavenegar 1.1.2 |
| WSGI | Gunicorn 27.0.1 |

Exact Python packages are pinned in `backend/requirements.txt`; container versions are in `infra/docker/compose.yaml` and the Dockerfiles.

## Django layout

The actual project uses `backend/config/` for settings, root URL configuration, ASGI and WSGI. Business applications live in `backend/apps/`. `AUTH_USER_MODEL` is `identity.User`.

## Environment files

- `.env.example`: local host development template.
- `.env.docker.example`: Docker demo template; copy it to the ignored `.env.docker` file.
- Real secrets must be unique per environment and must not be committed.

Required security settings include `DJANGO_SECRET_KEY`, `JWT_SIGNING_KEY`, `OTP_DIGEST_SECRET`, and `OTP_IDENTIFIER_SECRET`. Database credentials are supplied with `DB_*`. Redis is supplied with `REDIS_URL` and `REDIS_KEY_PREFIX`.

## Database and migrations

PostgreSQL is the configured database. The Docker backend startup runs:

```bash
python manage.py migrate --noinput
python manage.py collectstatic --noinput
```

The repository contains initial and subsequent migrations for the implemented apps. Validate pending schema changes with:

```bash
python backend/manage.py makemigrations --check --dry-run
```

## API/authentication configuration

- API root: `/api/v1/`.
- Default DRF authentication: `RevocationAwareJWTAuthentication`.
- Default permission: `IsAuthenticated`.
- Public endpoints explicitly override authentication/permission.
- Access JWT: 10 minutes; Refresh JWT: 7 days; rotation and blacklist enabled.
- CSRF and credentialed cookie requests are enabled for Customer Auth.
- CORS/CSRF trusted origins are environment-driven.

## OTP and SMS settings

OTP policy: six digits, 120-second challenge TTL, five verification attempts, 60-second resend cooldown, 5 phone requests and 50 IP requests per 15-minute fixed window. Redis Lua scripts apply rate-limit/verification operations atomically. Redis outage fails closed.

`SMS_PROVIDER=console` is for local DEBUG only and prints the OTP to backend logs. `SMS_PROVIDER=kavenegar` uses the Kavenegar Verify Lookup SDK and requires `SMS_API_KEY` and `SMS_TEMPLATE_NAME`; timeout is `SMS_TIMEOUT`.

## Table and payment settings

- `TABLE_SESSION_TTL_SECONDS` defaults to 14400 (4 hours) and controls table-session lifetime.
- `TABLE_QR_TOKEN_TTL_SECONDS` defaults to 2592000 (30 days), must be greater than zero, and controls the lifetime of newly issued or rotated table QR tokens. It is independent of the table-session TTL. Changing this setting does not rewrite expiry timestamps already stored for existing QR tokens.
- Migration `tables.0002_restauranttable_qr_token_expires_at` adds the QR expiry timestamp and assigns the configured lifetime to QR tokens that existed when the migration ran.
- Table-access rate-limit settings are `TABLE_ACCESS_*`.
- ZarinPal configuration uses `ZARINPAL_SANDBOX`, `ZARINPAL_MERCHANT_ID`, `ZARINPAL_TIMEOUT_SECONDS`, optional API base URL, and StartPay base URL.
- Internal amounts use whole Toman `Decimal`; ZarinPal receives Rial through the payment adapter (10 Rial per Toman).

## Security boundary

The Docker demo uses HTTP and `DJANGO_DEBUG=True`. Do not expose it directly to the internet. Production requires HTTPS, secure cookie flags, `DEBUG=False`, trusted host/origin settings, public callback URL, secret management, backups, monitoring and a deployment/security review.
