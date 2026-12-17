# QR Restaurant Ordering System — Frontend

React customer and staff web application built with Vite. In the current MVP, restaurant management screens are placeholders; catalog, table, and restaurant settings are managed through Django Admin.

## Stack

- React 19
- React Router 8
- Vite 8
- Lucide React
- CSS

## Requirements

- Node.js 22
- npm (lockfile is committed)
- Backend reachable at the configured API base URL

## Local development

From `frontend/`:

```bash
npm ci
npm run dev
```

By default, the API client uses `http://127.0.0.1:8000/api/v1`. Override it with `VITE_API_BASE_URL` when the backend runs elsewhere. The Docker build sets `VITE_API_BASE_URL=/api/v1`; Nginx proxies `/api/` to Django so the demo uses one origin.

## Quality checks

```bash
npm run lint
npm run build
```

## Feature layout

```text
src/
├── app/                 # router and root layout
├── features/
│   ├── authentication/  # customer OTP and token refresh
│   ├── catalog/         # public menu and item details
│   ├── customer/        # QR and table-session flows
│   ├── cart/            # cart context and cart page
│   ├── checkout/        # checkout and payment initiation
│   ├── orders/          # order history, details, payment result, kitchen
│   ├── staff/           # staff OTP login and layout
│   └── management/      # placeholder management routes
├── shared/              # reusable UI and formatting helpers
└── styles/              # global and feature styling
```

## Authentication/session behavior

- Access JWT is held in JavaScript memory only; do not persist it in `localStorage`.
- Refresh JWT is an HttpOnly cookie set by the backend and sent with `credentials: include` on auth requests.
- CSRF token is fetched from `/customer-auth/csrf/` and sent with protected auth POST requests.
- A refresh attempt restores an Access JWT after page reload while the refresh cookie is valid.
- Table session token is stored in `sessionStorage` and sent in `X-Table-Session` where required.

## Current limitations

- The customer UI has no logout control even though backend logout APIs exist.
- Management pages are placeholders; use Django Admin.
- Cancellation/refund UI and workflow are not implemented.
- Kitchen access is gated by Django `is_staff`, not a fine-grained role system.
