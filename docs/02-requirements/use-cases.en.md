# Use Cases

## Actors

- **Customer:** A customer who opens the menu through a table QR code.
- **Kitchen Staff:** An authorized kitchen employee.
- **Manager:** The restaurant manager.
- **Payment Gateway:** The external payment service.
- **SMS Gateway:** The external SMS delivery service.

## UC-01 — View a Table's Menu

**Primary actor:** Customer  
**Precondition:** The QR code is valid.

**Main flow:**
1. The customer scans the QR code.
2. The frontend sends the QR token to the backend.
3. The backend resolves the table.
4. The backend returns the active public menu.
5. The customer views categories, foods, and food details.

**Alternative flow:** If the QR code is invalid, an understandable message is shown. If the table is inactive, the menu may remain viewable, but a new checkout is not allowed.

## UC-02 — Authenticate a Customer with OTP

**Primary actor:** Customer; **external actor:** SMS Gateway  
**Precondition:** The customer has entered a mobile number.

1. The customer requests an OTP.
2. The backend checks request limits and security conditions.
3. An OTP challenge is created and the code is submitted through the SMS Gateway.
4. The customer enters the received code.
5. The backend validates the code, expiry time, and attempt count.
6. On success, the existing Customer is retrieved or a new Customer is created.
7. Customer authentication credentials are issued.

**Alternative flow:** An incorrect/expired code, excessive attempts, or provider error must produce an appropriate response. None of these cases may mark the number as verified.

## UC-03 — Select Food and Add-ons

**Primary actor:** Customer

1. The customer opens a food item.
2. The customer sees the add-ons allowed for that food.
3. The customer may select zero or more add-on types.
4. The customer enters a quantity greater than one for an add-on if desired.
5. The food with its selected configuration is added to the cart.
6. Another selection of the same food with different add-ons is shown as a separate cart line.

## UC-04 — Checkout and Payment

**Primary actor:** Customer; **external actor:** Payment Gateway  
**Preconditions:** The customer is authenticated and the table has been identified from the QR code.

1. The customer reviews the cart and starts checkout.
2. The backend validates the Customer, Table, business hours, and order-acceptance setting.
3. The backend revalidates current Food, FoodAddOn, and price data.
4. The backend calculates the final amount using trusted data.
5. The backend creates an independent `Order` with price snapshots.
6. A `Payment`/`PaymentAttempt` is created and the customer is directed to the gateway.
7. The gateway returns/reports the payment result.
8. The backend verifies the result using a trusted mechanism.
9. If successful, the payment is marked successful and the order becomes eligible for kitchen visibility.
10. The customer views the invoice and order status.

**Alternative flows:** Payment failure, cancellation, timeout, duplicate callback, or an unknown result. None of these cases may send the order to the kitchen unless success has been verified.

## UC-05 — Track an Order

**Primary actor:** Customer

1. The customer signs in to their account.
2. The system retrieves the orders belonging to that Customer.
3. The customer opens an order's details.
4. The status of each `OrderItem` is displayed.
5. In the MVP, the page retrieves updates through Polling.

## UC-06 — Kitchen Preparation and Service Handover

**Primary actors:** Kitchen Staff and Service Staff (`MANAGER` may access both workflows).

1. The staff member signs in through the shared OTP flow.
2. The Kitchen API returns paid orders eligible for preparation to `KITCHEN` and `MANAGER` users.
3. Kitchen staff view each order item and its quantity, add-ons, and instructions.
4. Kitchen staff move each item through the allowed transitions `QUEUED → IN_PREPARATION → READY`.
5. The order becomes `READY` when every order item is READY; the customer can see the item/order status.
6. Service staff or a Manager opens the Service queue, which contains paid READY orders.
7. After physically handing the order to the customer, the Service/Manager user confirms delivery. The backend sets `COMPLETED`, `delivered_at`, and `delivered_by`, and creates an `ORDER_DELIVERED` `OrderActivity`.

**Authorization:** `IsKitchenStaff` allows `KITCHEN` and `MANAGER`; `IsServiceStaff` allows `SERVICE` and `MANAGER`. Kitchen users cannot record final delivery.

## UC-07 — Manage the Catalog

**Primary actor:** Manager

1. The manager signs in.
2. The manager creates, edits, or deactivates categories or foods.
3. The manager changes current prices, active state, or availability.
4. The manager defines add-ons and associates them with applicable foods.
5. The manager sets the price for each `FoodAddOn` association.

## UC-08 — Manage Tables and QR Codes

**Primary actor:** Manager

1. The manager creates a new table.
2. The system generates a unique table token.
3. A printable QR code is generated.
4. The manager may deactivate the table; historical orders are retained.

## UC-09 — Manage Order-Acceptance Hours

**Primary actor:** Manager

1. The manager configures the restaurant's shared opening and closing times.
2. The manager may turn `orders_enabled` on or off.
3. During checkout, the backend checks both conditions.
4. When ordering is closed, menu browsing and order-history access remain available.

## UC-10 — Request Cancellation and Process a Refund

**Primary actor:** Customer; **decision maker:** Manager/authorized Staff

1. The customer submits an order-cancellation request.
2. The request is stored with a pending-review status.
3. An authorized employee reviews the request and preparation status.
4. The employee approves or rejects the request.
5. If approved and a successful payment exists, a Refund is initiated.
6. The Refund status is tracked separately until the provider returns a result.

**Note:** Exact cancellation eligibility conditions, time limits, and partial-refund rules still require a decision.

## UC-11 — Manager Sign-in and Management Dashboard

**Primary actor:** Manager

**Precondition:** The account is active and has `staff_role=MANAGER`.

1. The manager enters a mobile number at `/management/login`.
2. The application reuses the existing OTP and JWT flow; it does not create a separate manager account or token system.
3. The frontend reads the existing staff profile endpoint and accepts only the exact `MANAGER` role.
4. The manager opens `/management` and views the dashboard.
5. The backend independently enforces the `MANAGER` permission on every management request, regardless of the frontend route guard.

**Alternative flow:** Customers, Kitchen, and Service users must be denied even when they navigate directly to a URL or manually submit a management API request. Inactive accounts and invalid sessions are rejected.

## UC-12 — Manage Staff Accounts

**Primary actor:** Manager

**Preconditions:** The manager is signed in with an active, pre-provisioned account whose `staff_role=MANAGER`. An employee's mobile number must be provisioned through this flow before the employee first requests an OTP.

**Main flow:**
1. The manager views and searches only staff accounts with the `KITCHEN` or `SERVICE` role. `CUSTOMER` and `MANAGER` accounts are not part of this list.
2. To create a staff member, the manager submits the mobile number, first name, last name, and one of the roles `KITCHEN` or `SERVICE`.
3. The backend checks phone-number uniqueness across the entire `identity.User` table, regardless of the role of any existing account.
4. If the number is unused, the backend creates an active operational account with the selected role. `phone_verified_at` is null at creation, and no password or separate login credential is generated.
5. The employee uses the existing OTP flow with that number. After successful OTP verification, the existing account is retrieved and `phone_verified_at` is set; the staff profile can then be read through `GET /customer-auth/staff/me/`.
6. The manager may edit the name, change the role between `KITCHEN` and `SERVICE`, and change the account's active state. The phone number cannot be changed through this workflow.
7. Whenever the role or active state changes, the backend increments `token_version` so previously issued sessions do not remain valid.
8. Deactivation disables the account; the account and its history are not physically deleted.

**Alternative and error flows:**
- If the phone number belongs to any existing account (`CUSTOMER`, `KITCHEN`, `SERVICE`, or `MANAGER`), creation is rejected with `409 Conflict`; no role or account data is changed.
- If the number used the OTP flow before staff provisioning, the current OTP flow may have created a `CUSTOMER` account. A manager cannot convert that account into staff. Any exception must be reviewed outside this API through a trusted Superuser process.
- Invalid roles, invalid phone numbers, and fields outside the contract are rejected.
- An inactive account or an account whose role is not `MANAGER` cannot use the staff-management APIs.

**Security constraints:** An operational manager may view and manage only `KITCHEN` and `SERVICE` accounts. The manager's own account, `CUSTOMER` accounts, and other `MANAGER` accounts are out of scope. Assignable roles are limited to `KITCHEN` and `SERVICE`. Changing `phone_number`, granting `is_staff`, `is_superuser`, or Django permissions, and physically deleting an account are forbidden in this workflow. The backend must enforce all these constraints.

## UC-13 — Manager Search and Review Orders

**Primary actor:** Manager

**Main flow:**
1. The manager opens the Orders page in the portal.
2. The backend returns orders using permitted status, date-range, and search filters.
3. The manager views order details, items, price snapshots, payment state, and available activity history.

**Operational and security constraints:**
- The management Orders page is read-only in the initial release.
- The manager cannot change order or item statuses, confirm delivery, cancel orders, or initiate refunds from this page.
- Operational order transitions remain within the authorized Kitchen and Service workflows and the separate cancellation/refund capabilities.
- Every management endpoint for this capability must enforce the Manager permission on the backend.

**Implementation limitation:** No dedicated management order-list endpoint exists in the current runtime; this capability must be implemented in the `orders` Domain.

## Simplified Actor and Capability Diagram

```mermaid
flowchart LR
    C[Customer] --> QR[View menu via QR]
    C --> OTP[OTP authentication]
    C --> CO[Checkout and payment]
    C --> HIST[Order history and tracking]
    C --> CAN[Request cancellation]
    K[Kitchen Staff] --> KQ[View paid orders]
    K[Kitchen Staff] --> KS[Update item status]
    S[Service Staff] --> SQ[View READY orders and confirm handover]
    M[Manager] --> CAT[Manage Catalog]
    M --> TAB[Manage tables and QR]
    M --> SET[Configure hours and order intake]
    M --> CAN2[Review cancellation]
    PG[Payment Gateway] --> CO
    SMS[SMS Gateway] --> OTP
```
