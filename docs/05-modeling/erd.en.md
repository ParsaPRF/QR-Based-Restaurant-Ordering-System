# ERD — Implemented Schema Snapshot and Future Domain

This file is a conceptual ERD guide. The diagram below intentionally shows **implemented core entities only**. It does not claim that all planned domain concepts have database tables.

```mermaid
erDiagram
    USER ||--o{ ORDER : places
    CATEGORY ||--o{ MENU_ITEM : groups
    MENU_ITEM ||--o{ MENU_ITEM_ADDON : offers
    ADDON ||--o{ MENU_ITEM_ADDON : linked
    MENU_ITEM ||--o{ MENU_ITEM_INGREDIENT : composed_of
    INGREDIENT ||--o{ MENU_ITEM_INGREDIENT : used_in
    RESTAURANT_TABLE ||--o{ TABLE_SESSION : creates
    USER o|--o{ TABLE_SESSION : attached_to
    RESTAURANT_TABLE ||--o{ ORDER : identifies
    TABLE_SESSION ||--o{ ORDER : context_for
    ORDER ||--|{ ORDER_ITEM : contains
    MENU_ITEM ||--o{ ORDER_ITEM : source
    ORDER ||--o{ ORDER_ACTIVITY : records
    USER ||--o{ ORDER_ACTIVITY : acts
    ORDER_ITEM o|--o{ ORDER_ACTIVITY : context_item
    ORDER_ITEM ||--o{ ORDER_ITEM_ADDON : selects
    ORDER ||--|| PAYMENT : has
    PAYMENT ||--o{ PAYMENT_ATTEMPT : attempts
    USER ||--o{ REVOKED_ACCESS_TOKEN : revokes
```

## Implemented entities

`identity.User` (including `staff_role`), `customer_auth.RevokedAccessToken`, `catalog.Category`, `catalog.MenuItem`, `catalog.Addon`, `catalog.MenuItemAddon`, `catalog.Ingredient`, `catalog.MenuItemIngredient`, `tables.RestaurantTable`, `tables.TableSession`, `restaurant_settings.RestaurantSettings`, `orders.Order`, `orders.OrderItem`, `orders.OrderItemAddon`, `orders.OrderActivity`, `payments.Payment`, and `payments.PaymentAttempt`.

## Important constraints

- `Payment.order` is OneToOne; one logical Payment per Order.
- `PaymentAttempt` is unique by (`payment`, `attempt_number`) and has a unique idempotency key.
- `Order` protects ownership of a customer, table and table session; item and financial values have non-negative/positive constraints.
- Catalog association `MenuItemAddon` is unique by (`menu_item`, `addon`).
- Raw QR/session tokens are not stored; digests are stored.
- Money uses whole Toman Decimal fields; provider amounts and units are stored on attempts.

## Future concepts without current tables

`CancellationRequest`, `Refund`, dedicated order/item status-history entities, separate staff Role/Permission tables, and Notification history entities are not present in the current schema. Operational staff roles are stored directly in `identity.User.staff_role`. `OTPChallenge` is Redis data, not a relational table.

Before treating a conceptual ERD as a migration plan, compare with `backend/apps/*/models.py` and migrations.
