# API Outline

This document defines high-level endpoints. Request/Response contracts, status codes, permissions, and final schemas must be completed with OpenAPI during implementation.

**Proposed base path:** `/api/v1/`
**Format:** REST/JSON
**Production transport:** HTTPS

## 1. Tables and Public Catalog

All endpoints below are relative to the `/api/v1/` base path.

### Tables

| Method | Endpoint | Purpose | Access |
|---|---|---|---|
| POST | `/tables/qr/resolve/` | Validate a QR token and create an anonymous table session | Public |
| POST | `/tables/manual/verify/` | Verify a table number and manual access code, then create a session | Public + Redis rate limiting |
| GET | `/tables/sessions/current/` | Retrieve the current table session | `X-Table-Session` header |
| DELETE | `/tables/sessions/current/` | Revoke the current table session | `X-Table-Session` header |
| POST | `/tables/sessions/current/attach-customer/` | Attach the current table session to the authenticated customer | Customer + `X-Table-Session` header |

#### QR Resolution Request

Request body: `{"token": "<qr-token>"}`

A successful request returns HTTP `201 Created`. The response contains the table summary, session summary, and the raw `table_session_token`.

The raw table-session token is returned only when the session is created. The database stores only its digest.

Possible error responses:

- `404 Not Found`: invalid QR token.
- `409 Conflict`: table is unavailable or inactive.

#### Manual Table Verification Request

Request body: `{"table_number": "12", "access_code": "123456"}`

A successful request returns the same response structure as QR resolution.

Possible error responses:

- `400 Bad Request`: invalid table number or access code.
- `409 Conflict`: table is unavailable or inactive.
- `429 Too Many Requests`: verification attempts are rate-limited; the response includes `Retry-After`.
- `503 Service Unavailable`: the Redis-backed verification limiter is unavailable.

#### Manual Verification Rate-Limiting Policy

The endpoint enforces three independent limits within a 15-minute window:

| Scope | Maximum Requests |
|---|---:|
| Table/IP pair | 5 |
| Individual table, across all IPs | 50 |
| Individual IP, across all tables | 50 |

Every admitted verification request consumes capacity, regardless of whether the supplied credentials are valid. Requests rejected by the limiter do not increment counters.

All limit checks and counter updates are performed atomically in one Redis Lua script. If multiple limits are exceeded, `Retry-After` reflects the longest remaining TTL among the exceeded limits.

#### Table Session Requests

The client must send the raw session token in the `X-Table-Session` request header.

`GET /tables/sessions/current/` returns the current session summary.

`DELETE /tables/sessions/current/` revokes the current session and returns HTTP `204 No Content` when successful.

Missing, invalid, expired, or revoked session credentials return HTTP `401 Unauthorized`.

#### Attach Customer to Table Session

After successful customer authentication, the client can attach the current table session by calling:

`POST /tables/sessions/current/attach-customer/`

The request requires both:

- A valid customer Access Token in the `Authorization: Bearer` header.
- The current raw table-session token in `X-Table-Session`.

A successful request returns HTTP `200 OK` and the updated session summary.

A session already attached to another customer cannot be reassigned.

### Public Catalog

| Method | Endpoint | Purpose | Access |
|---|---|---|---|
| GET | `/catalog/categories/` | List active categories | Public |
| GET | `/catalog/foods/` | List displayable foods | Public |
| GET | `/catalog/foods/{food_id}/` | Retrieve food details and permitted add-ons | Public |

Catalog browsing is independent of table-session creation. Resolving a QR code establishes table context; it does not itself fetch the catalog.

## 2. Customer Access

| Method | Endpoint | Purpose | Access |
|---|---|---|---|
| GET | `/customer-auth/csrf/` | Set the CSRF cookie and return a CSRF token | Public |
| POST | `/customer-auth/otp/request/` | Request OTP delivery | Public + CSRF + rate limiting |
| POST | `/customer-auth/otp/verify/` | Verify OTP and issue authentication credentials | Public + CSRF + attempt controls |
| POST | `/customer-auth/token/refresh/` | Rotate the refresh token and issue a new access token | Refresh Cookie + CSRF |
| POST | `/customer-auth/logout/` | Revoke the current session | Customer (Bearer Access Token + CSRF) |
| POST | `/customer-auth/logout/all/` | Revoke all customer sessions | Customer (Bearer Access Token + CSRF) |
| GET | `/customers/me/` | Retrieve the current account | Customer |

### Authentication and Session Policy

- Authentication is passwordless and uses phone-number verification through OTP.
- OTP codes contain 6 digits and expire after 120 seconds.
- OTP verification allows up to 5 attempts. Resending is subject to a 60-second cooldown.
- OTP request limits are 5 requests per phone number and 50 requests per IP address within 15 minutes.
- Successful OTP verification returns an Access Token in the response body and sets the Refresh Token in an HttpOnly cookie.
- Access Token lifetime is 10 minutes. Refresh Token lifetime is 7 days.
- Refresh tokens are rotated on successful refresh. The previous refresh token is blacklisted.
- The `GET /customer-auth/csrf/` endpoint sets the CSRF cookie and returns a `csrfToken` value. CSRF-protected POST requests must include this value in the `X-CSRFToken` header.
- Both Access and Refresh Tokens contain the user's `token_version`. Authentication and refresh operations reject tokens whose version does not match the current user version.
- Current-device logout revokes the presented Access Token using its `jti`, blacklists the matching user's Refresh Token when valid, and clears the refresh cookie.
- Logout-all increments the user's `token_version`, invalidating previously issued Access and Refresh Tokens across all devices. It also blacklists the current user's valid Refresh Token and clears the current browser's refresh cookie.
- A missing, invalid, or foreign Refresh Token does not prevent access-token revocation during logout. A foreign user's Refresh Token must never be blacklisted by these operations.

## 3. Orders and Checkout

| Method | Endpoint | Purpose | Access |
|---|---|---|---|
| POST | `/orders/checkout/` | Validate the cart and create an initial Order/Payment | Customer |
| GET | `/orders/` | Customer order history | Customer |
| GET | `/orders/{order_id}/` | View the customer's own order details | Customer/authorized Staff |
| GET | `/orders/{order_id}/invoice/` | Retrieve an invoice | Owning Customer/authorized Staff |
| POST | `/orders/{order_id}/cancellation-requests/` | Request cancellation | Owning Customer |

The checkout body submits `food_id`, quantities, and FoodAddOn identifiers/quantities. The final amount submitted by the frontend is not authoritative.

Example request structure (no amount fields):

```json
{
  "items": [
    {"food_id": "<food-uuid>", "quantity": 2, "addons": [
      {"food_addon_id": "<food-addon-uuid>", "quantity": 1}
    ]}
  ],
  "customer_note": "<optional note>"
}
```

## 4. Payments

| Method | Endpoint | Purpose | Access |
|---|---|---|---|
| POST | `/payments/{payment_id}/initiate/` | Start or continue payment | Owning Customer or Application Workflow |
| POST | `/payments/webhooks/{provider}/` | Receive callback/webhook | Provider, with verification/signature checks |
| GET | `/payments/{payment_id}/status/` | View payment status | Owning Customer/authorized Staff |

The webhook endpoint must be protected independently of customer sessions and must validate the provider. Signature checks, IP allowlists, and server-to-server verification depend on the selected provider.

## 5. Kitchen

| Method | Endpoint | Purpose | Access |
|---|---|---|---|
| GET | `/staff/kitchen/orders/` | Queue of paid orders | Kitchen Staff |
| GET | `/staff/kitchen/orders/{order_id}/` | Order details | Kitchen Staff |
| PATCH | `/staff/kitchen/order-items/{item_id}/status/` | Change one item's status | Authorized Kitchen Staff |

The backend must enforce successful-payment eligibility; a UI filter is not sufficient.

## 6. Management

Proposed CRUD resources:
- `/staff/categories/`
- `/staff/foods/`
- `/staff/addons/`
- `/staff/food-addons/`
- `/staff/tables/`
- `/staff/orders/`
- `/staff/cancellation-requests/`
- `/staff/restaurant-settings/`

Each resource must check the relevant Role/Permission.

## 7. Money and Gateway Contract

**API unit:** Toman. All money fields in responses are numeric strings and are identified by `currency: "TOMAN"`.

Checkout response example:

```json
{
  "order": {
    "id": "<order-uuid>",
    "status": "PENDING_PAYMENT",
    "subtotal": "250000",
    "total": "275000",
    "currency": "TOMAN"
  },
  "payment": {
    "id": "<payment-uuid>",
    "status": "PENDING",
    "amount": "275000",
    "currency": "TOMAN"
  }
}
```

- Document money fields in OpenAPI as `string` with pattern `^[0-9]+$`; they are not JSON numeric values or Floats.
- Checkout requests accept identifiers and quantities only; no frontend amount is authoritative.
- Use the `Idempotency-Key` header for `POST /payments/{payment_id}/initiate/`. Repeating the same key returns the same Attempt; a deliberate retry after a definitive failure uses a new key.
- `PaymentAttempt.provider_amount` and `provider_amount_unit` store the amount/unit sent to the Provider.
- If the Provider requires Rial, the Adapter multiplies Toman by 10; if it requires Toman, the amount is unchanged. The actual Provider contract will be taken from its official documentation after selection.
- A Callback only triggers verification; the Backend must validate request authenticity and match amount/unit/reference according to the Provider contract. The browser Return URL alone is not proof of payment.
- A timeout or ambiguous result is `UNKNOWN`; reconcile before creating another Attempt.

See `../05-modeling/money-and-gateway-design.en.md` and ADR-0006 for details.

## 8. Contract Considerations


- The API must return validation errors in a consistent structure.
- All list endpoints must support pagination.
- Status-changing endpoints must validate permissions, the current status, and the requested transition.
- Checkout and payment callbacks must be safe under repeated requests (idempotent).
- The API schema must be versioned and updated alongside the code.
- Endpoint names and HTTP methods in this document are an outline, not the final contract.
