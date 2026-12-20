# Project Structure — Current and Planned

This document distinguishes paths that exist today from future modules. The repository tree is the source of truth for current files.

## Current repository layout

```text
.
├── backend/
│   ├── apps/
│   │   ├── identity/
│   │   ├── customer_auth/
│   │   ├── catalog/
│   │   ├── tables/
│   │   ├── restaurant_settings/
│   │   ├── orders/
│   │   └── payments/
│   ├── config/
│   ├── tests/
│   ├── Dockerfile
│   ├── manage.py
│   └── requirements.txt
├── frontend/
│   ├── src/app/
│   ├── src/features/
│   ├── src/shared/
│   ├── Dockerfile
│   └── nginx.conf
├── infra/docker/compose.yaml
├── docs/
├── .env.example
└── .env.docker.example
```

## Backend app ownership

| App | Current responsibility |
|---|---|
| `identity` | Shared custom Django User |
| `customer_auth` | OTP, SMS dispatch, Redis rate limits, JWT lifecycle and revocation |
| `catalog` | Category, MenuItem, Addon, MenuItemAddon, public menu |
| `tables` | RestaurantTable, TableSession, QR/manual access |
| `restaurant_settings` | Singleton operating hours/timezone/order intake |
| `orders` | Order/OrderItem/OrderItemAddon, Checkout, customer/kitchen APIs |
| `payments` | Payment, PaymentAttempt, ZarinPal adapter |

There is no `staff_access` or `notifications` Django app in the current repository. Those concepts are currently implemented minimally through Django `is_staff` and the SMS service in `customer_auth`.

## Frontend features

Actual folders include `authentication`, `catalog`, `customer`, `cart`, `checkout`, `orders`, `staff`, and `management`. The management routes currently render placeholder pages; they are not a functional React admin panel.

## Infrastructure

`infra/docker/compose.yaml` currently defines four services: `db`, `redis`, `backend`, and `frontend`. Named volumes persist PostgreSQL data, uploaded media, and collected static files. Redis is ephemeral and intentionally has persistence disabled. Nginx serves the frontend and proxies `/api/` and `/admin/` to Django.

## Future modules (not current folders)

- `staff_access`: only if a real role/permission domain model is required beyond `is_staff`/Django Groups.
- `notifications`: only if delivery history, templates, retries, and non-OTP messages are added.
- `management`: a planned app for the dashboard and management-request orchestration; this app does not exist in the current repository tree. It will not own Catalog, Tables, Orders, or Identity models.
- Cancellation/Refund domain models and APIs: required before those workflows are advertised as implemented.

Do not create empty folders just to match a conceptual target diagram. Add a module when implementation starts and update this document in the same change.
