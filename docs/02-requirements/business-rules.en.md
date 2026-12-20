# Business Rules

These rules are independent of implementation details and must be enforced by the backend and automated tests.

| ID | Rule | Status |
|---|---|---|
| BR-001 | An order may enter the kitchen queue only after successful payment has been verified. | Confirmed |
| BR-002 | An order may only be placed by a customer with a verified mobile number. | Confirmed |
| BR-003 | Customer authentication is passwordless and OTP-based. The first successful verification creates a `Customer` account; later sign-ins retrieve the same account. | Confirmed |
| BR-004 | Browsing the menu does not require authentication. | Confirmed |
| BR-005 | Each checkout creates an independent `Order`; a new order is never appended to an earlier order, even for the same customer and table. | Confirmed |
| BR-006 | Each table QR code has a unique, stable token that points to that table. | Confirmed |
| BR-007 | Deactivating a table prevents new orders from that table, but historical orders and their associations must be retained. | Confirmed |
| BR-008 | All add-ons are optional in the MVP; a food item can be ordered without any add-on. | Confirmed |
| BR-009 | The selected quantity of an add-on may be greater than one. | Confirmed |
| BR-010 | Two selections of the same food with different add-on configurations must be represented as separate `OrderItem` records. | Confirmed |
| BR-011 | Food and add-on prices are snapshotted at purchase time; later Catalog price changes must not affect existing orders. | Confirmed |
| BR-012 | Amounts submitted by the frontend are untrusted; the backend recalculates prices and totals. | Confirmed |
| BR-013 | An add-on's applicable price may depend on the `FoodAddOn` association, not only on the `AddOn` itself. | Confirmed |
| BR-014 | `Food.is_active` indicates whether a food is active/listed in the Catalog; `Food.is_available` indicates whether it can currently be ordered. These are different concepts. | Confirmed |
| BR-015 | An inactive or unavailable food must not be accepted at checkout. | Confirmed |
| BR-016 | Each order item has its own preparation status; the overall order status must not replace item-level statuses. | Confirmed |
| BR-017 | `READY` means ready for customer collection; `COMPLETED` means the food has actually been handed over. | Confirmed |
| BR-018 | Only an active `SERVICE` or `MANAGER` user may record `COMPLETED`, and only for a paid order whose items are all READY. | Confirmed |
| BR-019 | The customer submits a cancellation request; an authorized staff member decides whether to approve or reject it. | Confirmed |
| BR-020 | Cancellation and Refund have separate status lifecycles. Approval of a cancellation can start a refund, but does not mean that the refund has succeeded. | Confirmed |
| BR-021 | The MVP uses one shared business-hours window for all days; separate daily schedules and holiday calendars are out of scope. | Confirmed |
| BR-022 | New orders may be accepted only when `orders_enabled = true` and the restaurant-local time is within business hours. | Confirmed |
| BR-023 | Disabling order acceptance must not disable menu browsing or order-history access. | Confirmed |
| BR-024 | No service fee is added in the MVP. | Confirmed |
| BR-025 | SMS is required for OTP; a `READY` SMS notification is not required in the MVP. | Confirmed |
| BR-026 | Kitchen sound alerts are not part of the MVP. | Confirmed |
| BR-027 | The cart is primarily frontend state in the MVP; frontend prices and availability are never the backend source of truth. | Confirmed |
| BR-028 | Payment callback processing must be idempotent when the provider sends duplicate returns. | Confirmed |
| BR-029 | Production SMS delivery must not log raw OTP values; the local DEBUG-only Console provider may emit OTPs for manual demo testing. | Confirmed |
| BR-030 | Business-hours timestamps are interpreted using the restaurant's configured time zone. | Confirmed |
| BR-031 | Overnight business-hours windows are not supported in the MVP; opening time must be earlier than closing time. | Confirmed |
| BR-032 | The validity period of an order in pending-payment state and the resource-release behavior have not been specified. | TBD |
| BR-033 | The MVP supports full refunds only; each Payment may have at most one Refund, equal to `Payment.amount`. | Confirmed |
| BR-034 | Toman is the internal unit for all amounts; amounts must be whole, non-negative, and contain no fractional Toman. | Confirmed |
| BR-035 | Backend financial calculations use Decimal; Float and implicit rounding are prohibited. | Confirmed |
| BR-036 | The API exposes money as a numeric string with `currency: "TOMAN"`; Checkout does not accept an authoritative amount from the frontend. | Confirmed |
| BR-037 | Conversion to the Gateway's required unit occurs only in the Adapter according to Provider documentation; if Rial is required, the conversion factor is 10. | Confirmed |

## Data-Consistency Rules

- An order is associated with its customer and table at creation time. Deactivating or changing current entities must not erase historical order data.
- Food and add-on names and amounts must be snapshotted in order-item data so that a historical invoice can be reconstructed.
- An unpaid order must not be hidden from the kitchen only by a UI filter; kitchen eligibility must be enforced in a backend query or service.

- Each Order has exactly one logical Payment; retries are recorded as PaymentAttempt rows.
- Payment amount equals Order.total, and a full Refund amount equals Payment.amount.
- Provider amount and unit are persisted for each PaymentAttempt so callbacks can be matched against the exact attempt.
- If a payment succeeds but its callback is received twice, the system must not create duplicate orders or apply the payment-success transition twice.
