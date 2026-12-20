# Backend Module Decomposition — Current Ownership

The module boundaries below describe the current Django application structure, not an intended folder tree.

| Django app | Owns | Depends on / coordinates with |
|---|---|---|
| `identity` | Shared custom User, identity fields, and operational `staff_role` | Django auth framework |
| `customer_auth` | OTP policy/verification, SMS service call, token issue/refresh/logout/revocation | `identity`, Redis |
| `catalog` | Category, MenuItem, Addon and MenuItemAddon | Django ORM/media storage |
| `tables` | RestaurantTable, QR/manual credentials, TableSession | `identity`, Redis rate limiter |
| `restaurant_settings` | Singleton operating hours/timezone/order-intake switch | Django ORM |
| `orders` | Checkout, snapshots, orders/items, customer and kitchen APIs | Catalog, Tables, Restaurant Settings, Payments |
| `payments` | Payment, PaymentAttempt and ZarinPal adapter | Orders, external ZarinPal API |

## Concepts without current module boundaries

- **Staff Access:** not a separate app. Staff reuse the shared OTP flow; `identity.User.staff_role` stores `CUSTOMER`, `KITCHEN`, `SERVICE`, or `MANAGER`. `IsKitchenStaff` allows `KITCHEN`/`MANAGER`; `IsServiceStaff` allows `SERVICE`/`MANAGER`. Django `is_staff` is only the Django Admin gate. Fine-grained permissions for management CRUD operations remain future work.
- **Notifications:** not a separate app. Customer Auth calls its SMS service directly. OTP generation/verification remains in Customer Auth.
- **Cancellation/Refund:** no current model or API. The conceptual domain separation in modeling documents is a future design target.

## Dependency rules in practice

- Orders owns order snapshots and operational status; it reads current Catalog values during Checkout.
- Orders coordinates table/session and Restaurant Settings validation.
- Payments owns the provider-facing request/Verify and PaymentAttempt records; Orders does not perform provider conversion.
- Redis is a temporary store; PostgreSQL owns persistent business records.
- Avoid circular imports and keep cross-app coordination in service functions with explicit inputs.

## Planned Management Boundary (Not Implemented)

The proposed Django app `management` owns the dashboard and genuinely cross-domain management capabilities. It must not duplicate other domains' models or CRUD logic. The unified route contract lives under `/api/v1/management/`, while each capability's Views, Serializers, validation, and Services remain in the owning Domain.

| Management area | Backend owner | Responsibility |
|---|---|---|
| Dashboard | `management` | Read-only aggregation of Orders, Catalog, Tables, and Restaurant Settings metrics |
| Catalog | `catalog/management_api/` | CRUD for categories, foods, ingredients, add-ons, and associations |
| Tables | `tables/management_api/` | Table management, activation, access codes, and QR operations |
| Staff | `identity/management_api/` | Operational account and role management under least-privilege constraints |
| Orders | `orders/management_api/` | Managerial search and order review; status changes remain within allowed workflows |
| Settings | `restaurant_settings/management_api/` | Restaurant profile and operating-setting updates |

`management/urls.py` may aggregate Domain URLs under a common prefix; URL aggregation does not transfer ownership of domain logic to the Management app. These paths are design targets and are not registered in the current runtime.
