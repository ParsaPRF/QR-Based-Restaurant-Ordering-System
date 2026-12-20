# Orders Class Design — Current Implementation

## `Order`

Implemented in `backend/apps/orders/models.py`.

- UUID primary key.
- Customer FK, RestaurantTable FK, TableSession FK.
- `status`, `subtotal`, `total`, `currency` (`TOMAN`), `customer_note`.
- `idempotency_key` and `checkout_fingerprint` support safe checkout retries.
- `ready_at`, `delivered_at`, `delivered_by`, `created_at`, and `updated_at`. `delivered_by` identifies the staff user who confirmed handover.
- One logical Payment is linked through `Payment.order` OneToOne.

Current Order status choices: `PENDING_PAYMENT`, `QUEUED`, `IN_PREPARATION`, `READY`, `COMPLETED`, `CANCELLATION_REQUESTED`, `CANCELLED`, `EXPIRED`. The last three enum values do not have a working cancellation or automatic-expiry workflow yet.

## `OrderItem`

- UUID, Order FK, MenuItem FK.
- `food_name_snapshot`, `unit_price_snapshot`, `quantity`, `line_total`, `special_instructions`, status and timestamps.
- Item status choices are exactly `QUEUED`, `IN_PREPARATION`, `READY`.
- `COMPLETED` is Order-level, not an item state.

## `OrderItemAddon`

Stores selected `MenuItemAddon`, add-on name/price snapshots, quantity, and line total. The same food with different add-on configurations remains separate OrderItem rows.

## Checkout service

`create_order_from_checkout` validates:

- a non-empty bounded Idempotency-Key;
- a valid active table session attached to the authenticated customer;
- restaurant `orders_enabled` and local opening hours;
- current MenuItem and MenuItemAddon availability and prices;
- positive quantities and calculated totals.

The Order, items, snapshots and initial Payment are persisted atomically. Gateway network calls happen after the transaction. Repeating the same key and payload returns the original Order/Payment; reusing the key with a different fingerprint is rejected.

## Kitchen APIs

Only payments with `Payment.Status.SUCCESS` are eligible for the kitchen queue. Kitchen APIs use `IsKitchenStaff` (`KITCHEN` or `MANAGER`); item transitions are `QUEUED → IN_PREPARATION → READY`. The Order becomes READY when all items are READY. Service delivery APIs use `IsServiceStaff` (`SERVICE` or `MANAGER`) and record the actual handover by setting `COMPLETED`, `delivered_at`, and `delivered_by`. Kitchen users cannot complete an order.

## `OrderActivity`

`OrderActivity` is implemented as an audit event with an actor User, Order, optional OrderItem, action, previous/next status, and creation timestamp. Current actions are `ITEM_STATUS_CHANGED`, `ORDER_READY`, and `ORDER_DELIVERED`.

## Not implemented

No `CancellationRequest`, Order/Item status-history model, cancellation API, refund relation or automatic pending-payment expiry exists in the current Orders app. These remain future domain work, even though enum values and conceptual diagrams may mention them.
