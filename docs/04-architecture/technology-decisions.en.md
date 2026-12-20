# Technology Decisions — Current Baseline

| Concern | Current decision / implementation |
|---|---|
| Architecture | Modular Monolith, one Django deployment |
| Frontend | React 19 + Vite 8 + React Router |
| Backend | Python 3.13 + Django 5.2.20 + DRF 3.18.3 |
| Database | PostgreSQL 17 |
| Temporary state | Redis 8 for OTP challenges and rate limiting |
| API | Versioned REST/JSON under `/api/v1/` |
| Customer authentication | Phone OTP, custom User, JWT Access + HttpOnly Refresh cookie |
| Token policy | Access 10 min, Refresh 7 days, rotation, blacklist, token-version checks, access JTI revocation |
| CSRF | CSRF cookie/token for auth POST requests using credentials |
| Staff access | Shared phone OTP flow plus `identity.User.staff_role`; `IsKitchenStaff` allows KITCHEN/MANAGER and `IsServiceStaff` allows SERVICE/MANAGER. `is_staff` is only for Django Admin. |
| Order status | REST polling; current customer order and kitchen pages poll every 5 seconds |
| SMS | Kavenegar Verify Lookup adapter; Docker demo defaults to Console provider |
| Payment | ZarinPal REST API v4 adapter with Sandbox/Production URL configuration |
| Infrastructure | Docker Compose with PostgreSQL, Redis, backend, and Nginx frontend |

## OTP policy

- Six-digit cryptographically random OTP.
- Challenge TTL: 120 seconds.
- Single-use verification; maximum 5 attempts.
- Resend cooldown: 60 seconds.
- Phone limit: 5 requests per 15 minutes.
- IP limit: 50 requests per 15 minutes.
- Redis Lua scripts make verification and rate-limit operations atomic; Redis outage fails closed.

## Monetary policy

All internal values are whole Toman amounts stored/calculated with Decimal. ZarinPal adapter converts Toman to Rial at the provider boundary. Each Order has one logical Payment; retries create PaymentAttempt rows.

## Open decisions / future work

- Cancellation and refund lifecycle, provider refund API, and audit history.
- Expiry/reconciliation policy for pending/unknown payments.
- Fine-grained least-privilege permissions for management CRUD operations and the full React management portal; operational Kitchen/Service role gates already exist.
- Background jobs (only if an actual scheduled/async need is introduced).
- Production observability, backups, retention, deployment, and security settings.
- Whether polling remains sufficient at expected usage.

## Explicit non-decisions

Redis use for OTP does not imply a Celery broker decision. JWT/refresh behavior for customers is already implemented and is not an open decision. ZarinPal request/Verify code exists; real account/Sandbox execution is an external verification task, not provider selection work.
