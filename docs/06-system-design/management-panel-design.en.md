# React Management Panel - Current Snapshot

**Reference:** `main@5876477`, 2026-12-22. The complete current feature, route, API, security and limitation matrix is maintained in [management-panel-design.fa.md](management-panel-design.fa.md).

The Manager portal is implemented at `/management` for Dashboard, Catalog (including AddOns), Staff, Tables/QR, and Restaurant Settings. The corresponding API namespace is `/api/v1/management/`; each domain retains ownership of its data and business logic. Backend `IsManager` permissions are enforced independently of the React route guard.

The `/management/orders` route and manager order-search API are not implemented. Full Ingredient CRUD is not available in the React Management UI and remains available through Django Admin. Cancellation/Refund is outside the current runtime.
