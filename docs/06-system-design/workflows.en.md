# System Workflows

<!-- BEGIN: table-qr-admin-workflow-en -->
## 0. QR Code Generation and Rotation in Django Admin

An authorized administrator opens the Restaurant Tables changelist, selects exactly one table, and runs `Rotate QR token for one selected table`. Django Admin creates a new unpredictable token, builds the customer URL as `FRONTEND_BASE_URL/q/<token>`, and renders a PNG QR code. The result page displays the table number and URL and provides a `Download QR Code (PNG)` link.

Only the token digest is persisted. The raw token is present in the generated URL and QR image and is not recoverable from the database. Running the action again rotates the token and invalidates the previous QR immediately; print a replacement and update the physical table copy.

The frontend base URL must be reachable from the customer's device. A default URL containing `localhost` is suitable only when the browser is running on the same machine as the application. For phone scanning, configure an appropriate LAN or public application URL and make sure the frontend is reachable through that address before generating the QR image.
<!-- END: table-qr-admin-workflow-en -->

## 1. Table Identification and Session Creation

Customers can browse the public menu without identifying a table. A valid table session is required before placing an order. Customers can establish table context by scanning a QR code or by manually entering the table number and its access code.

### 1.1. QR Code Resolution

```mermaid
sequenceDiagram
    actor Customer
    participant Browser
    participant API
    participant Tables

    Customer->>Browser: Scan table QR
    Browser->>API: Submit QR token
    API->>Tables: Resolve QR token digest
    Tables-->>API: Verify active table
    API->>Tables: Create anonymous TableSession
    Tables-->>API: Session token
    API-->>Browser: Table context + session token
    Browser-->>Customer: Confirm table context
```

The QR token is validated against its stored digest. If the token is invalid, the API rejects the request. If the table is inactive, a new session cannot be created. The public menu remains accessible independently of table identification.

### 1.2. Manual Table Verification

```mermaid
sequenceDiagram
    actor Customer
    participant Browser
    participant API
    participant Tables
    participant Redis

    Customer->>Browser: Enter table number and access code
    Browser->>API: Submit table number + access code
    API->>Redis: Atomically check and consume all three limits
    Redis-->>API: Allow or reject + Retry-After
    API->>Tables: Verify table and access code
    Tables-->>API: Verification result
    API->>Tables: Create anonymous TableSession
    Tables-->>API: Session token
    API-->>Browser: Table context + session token
    Browser-->>Customer: Confirm table context
```

Manual verification is rate-limited using Redis. The limiter atomically checks and consumes capacity across three scopes:

- Table/IP pair: 5 requests per 15-minute window.
- Table: 50 requests per 15-minute window, across all IP addresses.
- IP address: 50 requests per 15-minute window, across all tables.

Every request admitted by the limiter consumes capacity, whether the credentials are valid or invalid. A request rejected by the limiter does not increment any counter.

All limit checks and counter updates execute in a single Redis Lua script. When multiple limits are exceeded, `Retry-After` reflects the longest remaining TTL. Redis unavailability fails closed with HTTP 503; exceeding a limit results in HTTP 429.

### 1.3. Session Lifecycle

The browser sends the table session token with requests that require an active table context using the `X-Table-Session` header.

A table session:

- Is created anonymously after successful table verification.
- Has a limited validity period.
- Can be attached to a verified customer after OTP authentication.
- Can be revoked or expire.
- Does not grant customer identity or permission to place an order by itself.

After successful OTP verification, the authenticated customer is attached to the active table session. Deactivating a table revokes its active sessions. Historical orders remain preserved.

## 2. OTP Request and Verification

This workflow consists of two main stages: requesting an OTP and verifying the submitted code.

### 2.1. OTP Request

```mermaid
sequenceDiagram
    autonumber
    actor Customer
    participant UI as React
    participant API as Django API
    participant CA as Customer Auth
    participant Redis
    participant Notify as Notifications
    participant SMS as SMS Gateway

    Customer->>UI: Enter phone number
    UI->>API: Request OTP
    API->>CA: request_otp(phone, trusted_client_ip)

    CA->>CA: Validate and normalize phone to E.164
    CA->>CA: Derive HMAC identifiers for phone and IP
    CA->>Redis: Execute atomic rate-limit Lua Script

    Note over CA,Redis: Phone: 5 / 15m<br/>IP: 50 / 15m<br/>Cooldown: 60s

    alt Active phone cooldown
        Redis-->>CA: COOLDOWN + retry_after
        CA-->>API: Rate limit rejection
        API-->>UI: HTTP 429 + Retry-After
    else Phone or IP limit exceeded
        Redis-->>CA: RATE_LIMITED + retry_after
        CA-->>API: Rate limit rejection
        API-->>UI: HTTP 429 + Retry-After
    else Request allowed
        Redis-->>CA: ALLOWED (counters updated; cooldown created)

        CA->>CA: Generate 6-digit OTP using CSPRNG
        CA->>CA: Calculate HMAC-SHA256 digest
        CA->>Redis: Store challenge digest and state

        Note over CA,Redis: Challenge TTL = 120 seconds

        CA->>Notify: Request SMS delivery
        Notify->>SMS: Submit OTP message
        SMS-->>Notify: Provider submission result
        Notify-->>CA: Delivery submission result

        CA-->>API: OTP request result
        API-->>UI: Request response
    end

    Note over CA,Redis: Any Redis failure must stop the workflow with HTTP 503. No PostgreSQL fallback is allowed.
```

#### Rate Limiting Operational Policy

- The phone-based request limit is 5 requests per 15-minute window.
- The IP-based request limit is 50 requests per 15-minute window.
- A 60-second cooldown is enforced between consecutive requests for the same phone number.
- Time windows are calculated using the Redis server's time.
- Phone numbers must be normalized to the E.164 format before generating their HMAC identifiers.
- The client IP must be resolved from trusted server-side request metadata. Headers such as `X-Forwarded-For` may only be used when a trusted reverse proxy is correctly configured.
- A dedicated HMAC secret is used to derive phone and IP identifiers. This secret must be separate from the OTP digest secret.
- Cooldown validation, Phone and IP counter increments, limit checks, and cooldown creation must execute atomically in a Redis Lua Script.
- Requests rejected by an active cooldown do not increment the 15-minute counters.
- Requests that pass the cooldown check are counted in both counters, even if one of the rate limits is subsequently exceeded.
- Cooldown is created only when both Phone and IP limits are satisfied.
- When a limit is exceeded, the API must return HTTP 429 with a `Retry-After` header. The value is calculated from the remaining time until the applicable limit expires.
- If both Phone and IP limits are exceeded, the waiting time must be based on the maximum remaining TTL among the exceeded limits.
- Requests authorized by the rate limiter consume their quota even if SMS delivery subsequently fails.
- If Redis is unavailable, the API must return a controlled HTTP 503 response. PostgreSQL must not be used as a fallback.

### 2.2. OTP Verification

```mermaid
sequenceDiagram
    autonumber
    actor Customer
    participant UI as React
    participant API as Django API
    participant CA as Customer Auth
    participant Redis
    participant Identity
    participant DB as PostgreSQL

    Customer->>UI: Enter received OTP
    UI->>API: Submit OTP for verification
    API->>CA: verify_otp(phone, code)

    CA->>Redis: Retrieve challenge state
    CA->>Redis: Verify and consume challenge atomically

    alt Invalid OTP and attempts remain
        Redis-->>CA: Reject and increment failed attempts
        CA-->>API: Verification failure
        API-->>UI: Invalid code response
    else Expired or attempts exceeded
        Redis-->>CA: Challenge expired or blocked
        CA-->>API: Verification failure
        API-->>UI: Expired or blocked response
    else Valid OTP
        Redis-->>CA: Challenge verified and consumed
        CA->>Identity: Get or create User
        Identity->>DB: Retrieve or create User
        Identity->>DB: Update phone_verified_at
        DB-->>Identity: Persisted User
        Identity-->>CA: Verified User
        CA-->>API: Verification successful
        API-->>UI: Authentication success response
    end
```

### Finalized MVP OTP Policy

| Property | Value |
|---|---|
| Code length | 6 digits |
| Challenge validity | 120 seconds |
| Resend cooldown | 60 seconds |
| Maximum failed attempts per challenge | 5 |
| Delivery method | SMS |
| Reusability | No; each code is single-use |

### Operational and Security Rules

- OTP generation must use a cryptographically secure random-number generator (CSPRNG).
- The raw OTP is not stored in Redis; an HMAC-SHA256-based digest is stored instead.
- The HMAC secret must be separate from Redis and must not be committed to Git.
- Redis key identifiers must be derived from phone numbers using HMAC; raw phone numbers must not appear in Redis key names.
- Rate limiting is applied by phone number and IP address.
- Attempt counting and single-use challenge consumption must be atomic, preventing concurrent requests from reusing the same code.
- Notifications is responsible only for message delivery and provider outcomes; it must not implement OTP validation logic.
- Raw OTP values must not be stored in logs or general message-delivery records.
- Temporary challenge state is stored in Redis; no corresponding PostgreSQL ORM model is introduced.
- After successful verification, Customer Auth uses Identity to create or retrieve the User.
- The phone verification timestamp is persisted in the `phone_verified_at` field in PostgreSQL.
- If Redis is unavailable, the OTP workflow must fail with a controlled error; PostgreSQL must not be used as a fallback.
- The final token type, issuance, storage, and revocation strategy remains open and requires a separate architectural decision.

## 3. Checkout and Payment

```mermaid
sequenceDiagram
    actor Customer
    participant UI
    participant Checkout as Checkout Workflow
    participant Settings
    participant Catalog
    participant Orders
    participant Payments
    participant Gateway

    Customer->>UI: Confirm cart
    UI->>Checkout: Submit items + table context
    Checkout->>Settings: Check hours and orders_enabled
    Checkout->>Catalog: Revalidate food/add-on availability and prices
    Checkout->>Checkout: Recalculate total on server
    Checkout->>Orders: Create independent pending Order with snapshots
    Checkout->>Payments: Create Payment and PaymentAttempt
    Payments->>Gateway: Initiate payment
    Gateway-->>UI: Redirect/Payment URL (provider flow)
    Gateway-->>Payments: Callback/Webhook
    Payments->>Gateway: Verify transaction
    Payments->>Payments: Apply result once (idempotent)
    Payments->>Orders: Payment SUCCESS; move Order to QUEUED
```

**Invariant:** The order must not appear in the Kitchen Queue until a trusted payment result has been verified and recorded by the Backend.

## 4. Preparation and Customer Tracking

```mermaid
sequenceDiagram
    actor KitchenStaff
    participant KitchenUI
    participant API
    participant Orders
    actor Customer
    participant CustomerUI

    KitchenStaff->>KitchenUI: Open kitchen queue
    KitchenUI->>API: GET paid kitchen orders
    API->>Orders: Query kitchen-eligible orders
    Orders-->>API: Paid orders and items
    API-->>KitchenUI: Queue
    KitchenStaff->>KitchenUI: Change one item status
    KitchenUI->>API: PATCH order-item status
    API->>Orders: Validate transition and persist history
    Orders-->>API: Updated item
    CustomerUI->>API: Poll order status
    API-->>CustomerUI: Current item statuses
    CustomerUI-->>Customer: Show updated status
```

`READY` means ready for collection. `COMPLETED` means actual handover; the person responsible for recording it has not yet been determined.

## 5. Cancellation and Refund

```mermaid
sequenceDiagram
    actor Customer
    participant UI
    participant Orders
    actor Staff
    participant Payments
    participant Gateway

    Customer->>UI: Request cancellation
    UI->>Orders: Create CancellationRequest
    Orders-->>Staff: Pending request visible
    Staff->>Orders: Approve or reject

    alt Approved and payment exists
        Orders->>Payments: Start refund process
        Payments->>Gateway: Refund request
        Gateway-->>Payments: Refund result/reference
        Payments->>Payments: Update refund status
    else Rejected
        Orders->>Orders: Mark request rejected
    end
```

Cancellation approval and Refund success are separate events. Refund statuses such as `Pending`, `Accepted`, `Failed`, and `Unknown` must be finalized according to the selected gateway.

## 6. Order-Acceptance Constraint

Both conditions must be true during checkout:

1. `orders_enabled = true`
2. The current time in the restaurant's configured time zone is within the business-hours window.

Otherwise, a new order is rejected, while the public menu API and customer order history remain available.
