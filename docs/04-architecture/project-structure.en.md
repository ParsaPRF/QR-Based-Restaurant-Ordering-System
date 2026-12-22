# Project Structure - Current Snapshot

**Reference:** `main@5876477`, 2026-12-22. For the detailed Persian structure and ownership matrix, see [project-structure.fa.md](project-structure.fa.md).

The current Django apps are `identity`, `customer_auth`, `catalog`, `tables`, `restaurant_settings`, `orders`, `payments`, and `management`. The React app is organized under `src/app`, `src/features`, and `src/shared`. Current React feature areas include customer, catalog, cart, checkout, orders, staff, and management.

The Management UI is implemented for Dashboard, Catalog, AddOns, Staff, Tables/QR and Settings. There is no `/management/orders` route or manager order-search API in this snapshot. Full Ingredient CRUD is not available in the React Management UI; Django Admin is still used for that task.

Docker Compose defines `db`, `redis`, `backend`, and `frontend`. Nginx serves the React build, proxies `/api/` and `/admin/` to Django, and serves `/static/` and `/media/`. The backend is a Modular Monolith, not a set of microservices.
