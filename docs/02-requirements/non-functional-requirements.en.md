# Non-Functional Requirements

This document defines the expected quality attributes of the system. The business has not yet specified final performance and capacity targets; therefore, no unsupported SLA or numeric target is introduced here.

## 1. Security

- NFR-SEC-01: All staff and management endpoints must enforce authentication and authorization on the backend.
- NFR-SEC-02: A customer may access only orders belonging to their account; knowing an order ID alone does not grant access.
- NFR-SEC-03: OTPs must be single-use and protected by attempt and resend limits. Expiry, attempt limits, and rate-limit windows must be finalized before release.
- NFR-SEC-04: Raw OTP values, authentication tokens, and gateway secrets must not be written to logs.
- NFR-SEC-05: Amount calculation, price validation, food availability checks, and payment control must be performed on the backend.
- NFR-SEC-06: Production communication must use HTTPS.
- NFR-SEC-07: Sensitive information must be stored in environment variables or a secret store and must not be committed to Git.
- NFR-SEC-08: Customer, Kitchen Staff, and Manager access must be separated.
- NFR-SEC-09: Every management endpoint must enforce its allowed role on the backend independently of frontend controls; client-submitted identity or role values are not trusted.
- NFR-SEC-10: Staff-account management must not let an operational manager grant Superuser or Django Admin privileges.

## 2. Integrity and Correctness

- NFR-INT-01: An unpaid order must never appear in the kitchen API response.
- NFR-INT-02: Order creation and initial payment-record creation must remain consistent under intermediate failures; transaction boundaries and compensating behavior must be defined in backend design.
- NFR-INT-03: Payment callback processing must be idempotent.
- NFR-INT-04: Price snapshots must preserve historical invoices after Catalog changes.
- NFR-INT-05: Key relationships among Customer, Table, Order, OrderItem, and Payment must be protected by database constraints.
- NFR-INT-06: An `OrderItem` status may change only through permitted lifecycle transitions.


- NFR-INT-07: All monetary operations must use Decimal; fractional Toman, negative amounts, Float, and implicit rounding must be rejected.
- NFR-INT-08: The amount and unit sent to the Gateway must be persisted for each PaymentAttempt, and Verify results must be matched against those values.
- NFR-INT-09: Payment, Order, and Refund must preserve the defined monetary equalities: Payment.amount = Order.total and, in the MVP, Refund.amount = Payment.amount.

## 3. Reliability and Recovery

- NFR-REL-01: An SMS-service failure must not mark a mobile number as verified.
- NFR-REL-02: An unknown SMS-submission result must not trigger a blind retry before provider status is checked; doing so may send duplicate messages.
- NFR-REL-03: A temporary gateway failure must not be interpreted as successful payment.
- NFR-REL-04: Payment and Refund statuses must be traceable and reconcilable with provider reports.
- NFR-REL-05: Operational logs must include sufficient correlation/reference identifiers for troubleshooting without exposing confidential data.

## 4. Performance

- NFR-PERF-01: The public menu must be lightweight and suitable for mobile use.
- NFR-PERF-02: Food, order, and kitchen list endpoints must support appropriate pagination and filtering.
- NFR-PERF-03: Order-status polling must not create disproportionate backend load; the polling interval and behavior when a page is inactive must be defined during implementation.
- NFR-PERF-04: Numeric targets for response time, concurrent users, and daily order volume are still TBD.

## 5. Usability and Accessibility

- NFR-UX-01: The customer interface must be mobile-first and usable at common screen sizes.
- NFR-UX-02: Errors relating to payment, OTP, unavailable food, and restaurant closure must be clear and actionable.
- NFR-UX-03: The order page must display `READY` and current item statuses without requiring the customer to contact staff.
- NFR-UX-04: Management and kitchen forms must clearly communicate successful and failed operations.
- NFR-UX-05: The management portal must be Persian, right-to-left, and usable on desktop and mobile screen sizes.

## 6. Maintainability and Extensibility

- NFR-MNT-01: The backend must be organized as a Modular Monolith with clear module ownership and responsibilities.
- NFR-MNT-02: Business logic must not live only in Views/APIs; it must have appropriate application/domain services and tests.
- NFR-MNT-03: Schema changes must be managed through Django Migrations.
- NFR-MNT-04: The API contract must be versioned (for example, `/api/v1/`).
- NFR-MNT-05: Important architectural decisions must be recorded as ADRs.

## 7. Backup and Operations

- NFR-OPS-01: A PostgreSQL backup plan and a tested restore procedure must be defined before Production.
- NFR-OPS-02: Development and Production settings must be separated.
- NFR-OPS-03: Runtime health checks must be provided for the backend and database.
- NFR-OPS-04: Logs, gateway errors, SMS attempts, and order-status events must be traceable for support.

## Items Requiring Numeric Targets

1. Maximum acceptable menu-rendering and API response times.
2. Number of tables, daily orders, and concurrent users.
3. Availability target and RPO/RTO.
4. Exact limits for OTP sending and verification.
5. Retention period for order, payment, and log data.
