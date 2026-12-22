# Architecture Overview - Current Snapshot

**Reference:** `main@5876477`, 2026-12-22. The detailed current Persian architecture is maintained in [architecture-overview.fa.md](architecture-overview.fa.md).

The backend is a Django Modular Monolith. React/Vite is the independent frontend. In Docker, Nginx serves the React build and proxies `/api/` and `/admin/` to Gunicorn/Django. PostgreSQL stores persistent domain data; Redis holds temporary OTP and rate-limit state.

Current Django apps: `identity`, `customer_auth`, `catalog`, `tables`, `restaurant_settings`, `orders`, `payments`, and `management`. Current Manager UI: login, Dashboard, Catalog/AddOns, Staff, Tables/QR and Settings. Manager order search is not implemented.

Known non-runtime capabilities: cancellation/refund, pending-payment automatic cleanup, independent notification history, full Ingredient CRUD in React Management, Production HTTPS, backup/restore and monitoring. The Compose configuration is a local HTTP demo, not a production deployment.
