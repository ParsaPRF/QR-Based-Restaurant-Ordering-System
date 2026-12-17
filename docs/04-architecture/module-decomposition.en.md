# Backend Module Decomposition — Current Ownership

The module boundaries below describe the current Django application structure, not an intended folder tree.

| Django app | Owns | Depends on / coordinates with |
|---|---|---|
| `identity` | Shared custom User and identity fields | Django auth framework |
| `customer_auth` | OTP policy/verification, SMS service call, token issue/refresh/logout/revocation | `identity`, Redis |
| `catalog` | Category, MenuItem, Addon and MenuItemAddon | Django ORM/media storage |
| `tables` | RestaurantTable, QR/manual credentials, TableSession | `identity`, Redis rate limiter |
| `restaurant_settings` | Singleton operating hours/timezone/order-intake switch | Django ORM |
| `orders` | Checkout, snapshots, orders/items, customer and kitchen APIs | Catalog, Tables, Restaurant Settings, Payments |
| `payments` | Payment, PaymentAttempt and ZarinPal adapter | Orders, external ZarinPal API |

## Concepts without current module boundaries

- **Staff Access:** not a separate app. The staff frontend reuses OTP authentication and backend kitchen endpoints use Django `is_staff` (`IsAdminUser`). Fine-grained roles are future work.
- **Notifications:** not a separate app. Customer Auth calls its SMS service directly. OTP generation/verification remains in Customer Auth.
- **Cancellation/Refund:** no current model or API. The conceptual domain separation in modeling documents is a future design target.

## Dependency rules in practice

- Orders owns order snapshots and operational status; it reads current Catalog values during Checkout.
- Orders coordinates table/session and Restaurant Settings validation.
- Payments owns the provider-facing request/Verify and PaymentAttempt records; Orders does not perform provider conversion.
- Redis is a temporary store; PostgreSQL owns persistent business records.
- Avoid circular imports and keep cross-app coordination in service functions with explicit inputs.
