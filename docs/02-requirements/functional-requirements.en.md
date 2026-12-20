# Functional Requirements

**Version:** MVP / consolidated draft  
**Priorities:** `Must` is required for the MVP, `Should` is desirable in the MVP, and `Could` may be moved to a later version.

## A. QR and Public Menu

| ID | Requirement | Priority | Status |
|---|---|---|---|
| FR-001 | The system must open the restaurant menu when a customer scans a table QR code. | Must | Confirmed |
| FR-002 | The backend must resolve the QR token to the corresponding table. | Must | Confirmed |
| FR-003 | A user must be able to view the menu and categories without signing in. | Must | Confirmed |
| FR-004 | A user must be able to view food details, including name, description, image, price, and sales availability. | Must | Confirmed |
| FR-005 | An inactive table must not accept new orders; access to its historical orders must be retained. | Must | Confirmed |

## B. Cart and Food Selection

| ID | Requirement | Priority | Status |
|---|---|---|---|
| FR-006 | A customer must be able to add one or more foods to the cart. | Must | Confirmed |
| FR-007 | A customer must be able to select from the add-ons allowed for each food. | Must | Confirmed |
| FR-008 | All add-ons are optional in the MVP. | Must | Confirmed |
| FR-009 | A customer must be able to select more than one unit of an add-on. | Must | Confirmed |
| FR-010 | A customer must be able to edit or remove food quantities, add-ons, and cart lines. | Must | Confirmed |
| FR-011 | The same food with different add-on configurations must be recorded as separate `OrderItem` records. | Must | Confirmed |
| FR-012 | The frontend must display an item summary and estimated cart amount; only the backend-calculated amount is authoritative. | Must | Confirmed |

## C. Customer Account and OTP

| ID | Requirement | Priority | Status |
|---|---|---|---|
| FR-013 | The menu must be viewable without an account. | Must | Confirmed |
| FR-014 | Placing an order must require a verified mobile number. | Must | Confirmed |
| FR-015 | A customer must be able to request an OTP for their mobile number. | Must | Confirmed |
| FR-016 | The system must validate the OTP and issue customer authentication credentials only after successful verification. | Must | Confirmed |
| FR-017 | A persistent `Customer` account must be created on the first successful verification; later sign-ins must retrieve the existing account. | Must | Confirmed |
| FR-018 | An authenticated customer must be able to view their previous orders. | Must | Confirmed |
| FR-019 | A customer must be able to view details only for orders belonging to their own account; access to another customer's order is forbidden. | Must | Confirmed |

## D. Checkout and Payment

| ID | Requirement | Priority | Status |
|---|---|---|---|
| FR-020 | Checkout must validate the customer, table, business hours, and whether order acceptance is enabled. | Must | Confirmed |
| FR-021 | Before creating/confirming an order, the backend must revalidate food/add-on availability and their current prices. | Must | Confirmed |
| FR-022 | The backend must calculate the final amount and must not trust the amount submitted by the frontend. | Must | Confirmed |
| FR-023 | Each successful checkout must create an independent `Order`; it must not append to an earlier order for the customer or table. | Must | Confirmed |
| FR-024 | The system must be able to initiate payment for an order. | Must | Confirmed |
| FR-025 | The backend must verify the payment result through a trusted gateway mechanism. | Must | Confirmed |
| FR-026 | The system must prevent duplicate processing of callbacks/webhooks and duplicate application of payment results. | Must | Proposed |
| FR-027 | Only an order with successfully verified payment may enter the kitchen queue. | Must | Confirmed |
| FR-028 | A customer must be able to view the invoice/receipt for their order. | Must | Confirmed |
| FR-029 | Orders in pending-payment state must expire according to a policy; the exact duration and behavior are not yet defined. | Should | TBD |

## E. Kitchen and Order Status

| ID | Requirement | Priority | Status |
|---|---|---|---|
| FR-030 | Authorized kitchen staff must be able to sign in to the staff interface. | Must | Confirmed |
| FR-031 | The kitchen must see only paid orders eligible for preparation. | Must | Confirmed |
| FR-032 | The kitchen must be able to view each `OrderItem`, its quantity, add-ons, and instructions. | Must | Confirmed |
| FR-033 | Staff must be able to update the preparation status of each `OrderItem` independently. | Must | Confirmed |
| FR-034 | A customer must be able to view the current statuses of their order items. | Must | Confirmed |
| FR-035 | `READY` must mean that an item is ready for customer collection. | Must | Confirmed |
| FR-036 | `COMPLETED` may be recorded only after all order items are READY and a `SERVICE` or `MANAGER` user confirms the actual handover. | Should | Confirmed |

## F. Menu and Add-on Management

| ID | Requirement | Priority | Status |
|---|---|---|---|
| FR-037 | A manager must be able to create, edit, and deactivate categories. | Must | Confirmed |
| FR-038 | A manager must be able to create, view, edit, and deactivate foods. | Must | Confirmed |
| FR-039 | A manager must be able to change the current price of a food. | Must | Confirmed |
| FR-040 | A manager must be able to mark a food as available or unavailable. | Must | Confirmed |
| FR-041 | A manager must be able to manage add-ons and associate them with permitted foods. | Must | Confirmed |
| FR-042 | A manager must be able to set the price for a specific `FoodAddOn` association. | Must | Confirmed |

## G. Tables and QR Codes

| ID | Requirement | Priority | Status |
|---|---|---|---|
| FR-043 | A manager must be able to create and edit tables. | Must | Confirmed |
| FR-044 | The system must generate a QR code with a unique token for each table. | Must | Confirmed |
| FR-045 | A table QR code must remain stable unless a manager deliberately rotates/resets it. | Must | Confirmed |
| FR-046 | A manager must be able to activate or deactivate a table. | Must | Confirmed |

## H. Orders, Cancellation, and Restaurant Settings

| ID | Requirement | Priority | Status |
|---|---|---|---|
| FR-047 | A manager must be able to view and review orders. | Must | Confirmed |
| FR-048 | A customer must be able to submit a cancellation request for an eligible order. | Should | Confirmed |
| FR-049 | An authorized staff member must be able to approve or reject a cancellation request. | Should | Confirmed |
| FR-050 | If cancellation is approved and a successful payment exists, a refund process must start and be tracked separately from cancellation status. | Should | Confirmed |
| FR-051 | A manager must be able to set the restaurant's shared opening and closing times. | Must | Confirmed |
| FR-052 | A manager must be able to enable or disable new-order acceptance independently of business-hours settings. | Must | Confirmed |
| FR-053 | During checkout, the system must verify that the restaurant-local time is within business hours and order acceptance is enabled. | Must | Confirmed |
| FR-054 | When the restaurant is closed, new orders must be blocked while menu browsing and customer order-history access remain available. | Must | Confirmed |

## I. Notifications

| ID | Requirement | Priority | Status |
|---|---|---|---|
| FR-055 | The system must use an SMS service for OTP delivery. | Must | Confirmed |
| FR-056 | In the MVP, order-ready status must be shown on the order page; a `READY` SMS is not required. | Must | Confirmed |
| FR-057 | The system should record SMS delivery-attempt results for troubleshooting without storing raw OTP values in logs. | Should | Proposed |

## J. Dedicated Management Portal

| ID | Requirement | Priority | Status |
|---|---|---|---|
| FR-058 | A manager must be able to sign in to the React interface at `/management` using the existing OTP flow. | Must | Proposed |
| FR-059 | Every management API must enforce the exact `MANAGER` role on the backend; hiding a frontend page is insufficient. | Must | Proposed |
| FR-060 | The dashboard must show operational counts for orders, active menu items, active tables, and order-intake state. | Should | Proposed |
| FR-061 | A manager must be able to manage `KITCHEN` and `SERVICE` accounts; promoting an account to `MANAGER` or granting `is_staff`/`is_superuser` must remain outside this workflow. | Must | Proposed |
| FR-062 | A manager account must be created in advance by a Superuser or trusted provisioning process, be active, and have the exact `MANAGER` role; OTP alone must never grant a management role. | Must | Proposed |
| FR-063 | A manager must be able to create an active staff account using an unused phone number, first name, last name, and the `KITCHEN` or `SERVICE` role; `phone_verified_at` remains null until OTP verification. | Must | Proposed |
| FR-064 | If a phone number already belongs to any `identity.User` account, staff creation must return `409 Conflict` and leave the existing account and role unchanged; automatic `CUSTOMER`-to-staff conversion is forbidden. | Must | Proposed |
| FR-065 | A new staff member must verify the phone number through the existing OTP flow; successful verification sets `phone_verified_at` on the pre-provisioned account and enables the profile at `GET /customer-auth/staff/me/`. | Must | Proposed |
| FR-066 | A manager may change only staff first name, last name, role between `KITCHEN` and `SERVICE`, and active state; the phone number cannot be changed through this workflow. | Must | Proposed |
| FR-067 | Whenever a staff role or active state changes, the backend must increment `token_version` to invalidate existing sessions; deactivation must not physically delete the account. | Must | Proposed |
| FR-068 | Staff list and detail APIs must return only `KITCHEN` and `SERVICE` accounts; reading or changing the manager's own account, any `CUSTOMER` or other `MANAGER`, and granting Django permissions are forbidden. | Must | Proposed |

## Additional Acceptance-Test Points

- One customer can have multiple independent orders.
- Two `OrderItem` records may reference the same food in one order if their add-on selections differ.
- The quantity of each add-on is recorded in `OrderItemAddOn`; selection is not represented by a Boolean alone.
- Changing the current `Food` or `FoodAddOn` price must not change an old order invoice.
