# Glossary

| Term | Definition in this project |
|---|---|
| QR Code | A scannable code placed on a table that points to that table's public identifier/token. |
| `RestaurantTable` | A record representing a physical restaurant table; it remains independent of historical orders. |
| `Customer` | A persistent customer account identified by a verified mobile number. |
| OTP | A one-time password used to verify ownership of a mobile number and provide passwordless sign-in. |
| Catalog | The module that manages categories, foods, add-ons, and current prices. |
| `Food` | A menu item that can be ordered; the current Django model is `MenuItem`. |
| `Ingredient` | A reusable catalog record describing an ingredient that appears in a menu item. |
| `MenuItemIngredient` | The association between a menu item and an ingredient, including quantity, unit, optionality, and display order. |
| `AddOn` | An optional extra that can be selected for a food item in the MVP. |
| `FoodAddOn` | The association that determines whether an add-on is available for a food and stores the price specific to that association. |
| Cart | A temporary collection of the customer's selections; in the MVP it is primarily maintained in the frontend. |
| Checkout | The server-side validation process that creates an order for payment. |
| `Order` | An independent purchase created by each checkout. |
| `OrderItem` | An order line representing a food item with a specific configuration. |
| `OrderItemAddOn` | An add-on selected for an order item, including quantity and name/price snapshots. |
| Snapshot Price | A copy of the title/price at purchase time; later Catalog price changes must not alter an existing order's amount. |
| `Payment` | The payment entity associated with an order. |
| Toman (`TOMAN`) | The internal unit for all project prices and amounts; an application-level API marker, not an ISO 4217 code. |
| Gateway Adapter | The Payments boundary that maps the internal Toman contract to the selected Provider's contract. |
| Provider Amount | The amount and unit/scale expected by the gateway and persisted for each PaymentAttempt. |
| `PaymentAttempt` | A distinct attempt to pay through the payment gateway. |
| `Refund` | A refund initiated after cancellation approval; it is separate from the cancellation request. |
| `CancellationRequest` | A customer request to cancel an order, subject to review by an authorized staff member. |
| Kitchen Queue | The set of paid orders eligible for kitchen preparation. |
| `READY` | All order items are ready for handover; each item independently reaches this state after preparation. |
| `OrderActivity` | An audit event recording an item status change, order-ready event, or delivery confirmation with its actor and timestamps. |
| `staff_role` | The operational role on `identity.User`: `CUSTOMER`, `KITCHEN`, `SERVICE`, or `MANAGER`; it is separate from Django Admin flags. |
| `COMPLETED` | The paid order has actually been handed over; only `SERVICE` or `MANAGER` may record the delivery after every item is READY. |
| Modular Monolith | A single deployable backend application organized around explicit module boundaries. |
| Polling | Periodic frontend requests to the API to retrieve the latest status. |
| ADR | Architecture Decision Record; a document that records an architectural decision and its rationale. |
| FR | Functional Requirement. |
| NFR | Non-Functional Requirement. |
| BR | Business Rule. |
| MVP | Minimum Viable Product: the smallest deliverable product that validates the core workflow. |
