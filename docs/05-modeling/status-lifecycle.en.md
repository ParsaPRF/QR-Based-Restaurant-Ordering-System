# Status Lifecycle — Runtime and Planned States

This document separates the states that exist in Django models from conceptual states that are still future work.

## 1. Order

Current `Order.Status` choices:

```text
PENDING_PAYMENT
QUEUED
IN_PREPARATION
READY
COMPLETED
CANCELLATION_REQUESTED   # enum value only; no cancellation workflow
CANCELLED                # enum value only; no cancellation workflow
EXPIRED                  # enum value only; no automatic expiry workflow
```

Runtime transitions currently driven by APIs:

```mermaid
stateDiagram-v2
    [*] --> PENDING_PAYMENT
    PENDING_PAYMENT --> QUEUED: payment verified by ZarinPal callback
    QUEUED --> IN_PREPARATION: at least one item starts
    IN_PREPARATION --> READY: all items become READY
    QUEUED --> READY: all items are already READY
    READY --> COMPLETED: SERVICE or MANAGER confirms actual handover
```

Payment success is stored in `Payment.status`, not in a separate `PAID` Order state. Kitchen queries require `Payment.Status.SUCCESS`.

## 2. OrderItem — current implementation

Current states: `QUEUED`, `IN_PREPARATION`, `READY`.

```mermaid
stateDiagram-v2
    [*] --> QUEUED
    QUEUED --> IN_PREPARATION
    IN_PREPARATION --> READY
```

`COMPLETED` is an Order-level state, not an OrderItem state. The API does not currently offer arbitrary rollback or item cancellation transitions.

## 3. Payment and PaymentAttempt

`Payment.Status`: `PENDING`, `SUCCESS`, `FAILED`, `CANCELLED`, `UNKNOWN`.

`PaymentAttempt.Status`: `INITIATED`, `REDIRECTED`, `VERIFYING`, `SUCCESS`, `FAILED`, `UNKNOWN`.

A ZarinPal callback triggers server-side Verify. `UNKNOWN` must not be interpreted as success; the current request API blocks blind retry for unresolved unknown payment results. Successful callback handling is idempotent for a payment already marked successful.

## 4. Cancellation and Refund — design only

`CancellationRequest` and `Refund` do not exist as current Django models. The conceptual future lifecycle is:

```mermaid
stateDiagram-v2
    [*] --> PENDING
    PENDING --> APPROVED
    PENDING --> REJECTED
```

```mermaid
stateDiagram-v2
    [*] --> PENDING
    PENDING --> SUBMITTED
    SUBMITTED --> SUCCESS
    SUBMITTED --> FAILED
    SUBMITTED --> UNKNOWN
    UNKNOWN --> SUCCESS
    UNKNOWN --> FAILED
```

Do not describe cancellation or refund APIs as available until models, authorization, idempotency, provider calls, and tests are implemented.

## 5. Pending-payment expiry

`Order.Status.EXPIRED` exists, but an automatic expiry scheduler/worker and resource cleanup policy were not found. The expiry period and reconciliation behavior remain TBD.

## 6. Authorization note

Kitchen item-status APIs require `KITCHEN` or `MANAGER` through `IsKitchenStaff`. The Service ready queue and delivery API require `SERVICE` or `MANAGER` through `IsServiceStaff`. Kitchen cannot complete an order. Delivery is allowed only for a paid READY order whose items are all READY; the API records `delivered_at`, `delivered_by`, and `OrderActivity.ORDER_DELIVERED`. Django `is_staff` controls Django Admin access only.
