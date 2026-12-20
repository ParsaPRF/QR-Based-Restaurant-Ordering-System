# API Outline — Current Runtime Routes

**API base:** `/api/v1/`
**Source of truth:** `backend/config/urls.py` and each app's `urls.py` in the Backend.

This file lists routes currently registered in Django. It is not a proposed endpoint wishlist. Request/response serializers remain the contract for detailed field validation.

## Generated OpenAPI reference (development only)

The Backend uses `drf-spectacular` to generate an OpenAPI schema from the current Django API configuration and schema annotations. When `DJANGO_DEBUG=True`, the following routes are registered at the application host:

| Resource | Path | Purpose |
|---|---|---|
| OpenAPI schema | `/api/schema/` | Generated API schema |
| Swagger UI | `/api/docs/` | Interactive API exploration and request testing |
| ReDoc | `/api/redoc/` | Readable API reference |

For the default Docker demo port, the browser URLs are `http://localhost:8080/api/docs/` and `http://localhost:8080/api/redoc/`. Replace `8080` with the configured `APP_PORT` if it differs. These routes are deliberately registered inside the Django `DEBUG` condition; they are not available when `DJANGO_DEBUG=False` and must not be documented as public production endpoints.

The generated schema complements this route outline: use it for operation-level request/response definitions, while this document remains the concise manually maintained route overview.

## Catalog — public

| Method | Path | Purpose | Access |
|---|---|---|---|
| GET | `/catalog/menu/` | Return active categories and available menu items, including each item's active add-ons and ingredients | Public |
| GET | `/catalog/items/{id}/` | Return one available menu item, its permitted add-ons, and its active ingredients | Public |

Both endpoints include ingredients in each menu item's `ingredients` field. Each ingredient entry contains `id`, `name`, `slug`, `description`, `image_url`, `quantity`, `unit`, and `is_optional`. Inactive ingredients are omitted from public responses. No public or separate ingredient-management endpoint has been added; ingredient management is performed through Django Admin.

## Restaurant Settings — public

| Method | Path | Purpose | Access |
|---|---|---|---|
| GET | `/restaurant/public-info/` | Return public restaurant profile and presentation settings | Public (`AllowAny`) |

Full runtime path: `/api/v1/restaurant/public-info/`.

## Tables

| Method | Path | Purpose | Access / headers |
|---|---|---|---|
| POST | `/tables/qr/resolve/` | Resolve a QR token and create a TableSession | Public; body contains QR `token` |
| POST | `/tables/manual/verify/` | Verify table number and six-digit access code; create a session | Public; rate limited |
| GET | `/tables/sessions/current/` | Return current session summary | `X-Table-Session` |
| DELETE | `/tables/sessions/current/` | Revoke current table session | `X-Table-Session` |
| POST | `/tables/sessions/current/attach-customer/` | Attach authenticated customer to active table session | Customer Bearer token + `X-Table-Session` |

QR tokens and table-session tokens are returned only when created; the database stores token digests. A table session is not a substitute for customer authentication.

## Customer Auth

| Method | Path | Purpose | Access / protection |
|---|---|---|---|
| GET | `/customer-auth/csrf/` | Set CSRF cookie and return CSRF token | Public |
| POST | `/customer-auth/otp/request/` | Request OTP | Public + CSRF + Redis rate limits |
| POST | `/customer-auth/otp/verify/` | Verify OTP and issue Access JWT + Refresh cookie | Public + CSRF + attempt limit |
| POST | `/customer-auth/token/refresh/` | Rotate refresh token and issue new access token | HttpOnly Refresh Cookie + CSRF |
| POST | `/customer-auth/logout/` | Revoke current access/refresh session | Authenticated + CSRF |
| POST | `/customer-auth/logout/all/` | Revoke all sessions by token-version increment | Authenticated + CSRF |
| GET | `/customer-auth/staff/me/` | Return the authenticated staff role/profile | Bearer token; CUSTOMER accounts receive 403 |

Current token policy: Access lifetime 10 minutes; Refresh lifetime 7 days; refresh rotation and blacklist enabled. The Access JWT is held in Frontend memory. The Refresh Token is an HttpOnly cookie scoped to the customer-auth API path. CSRF token is sent in `X-CSRFToken`.

## Orders

| Method | Path | Purpose | Access / headers |
|---|---|---|---|
| POST | `/orders/checkout/` | Validate cart; create independent Order and Payment | Customer Bearer token, `X-Table-Session`, `Idempotency-Key` |
| GET | `/orders/` | List orders belonging to the authenticated customer | Customer Bearer token |
| GET | `/orders/{order_id}/` | Retrieve one order belonging to the authenticated customer | Customer Bearer token |
| GET | `/orders/kitchen/` | List paid active orders and orders delivered today | `KITCHEN` or `MANAGER` role |
| PATCH | `/orders/kitchen/items/{item_id}/status/` | Change an item's preparation state | `KITCHEN` or `MANAGER` role |
| GET | `/orders/service/ready/` | List orders ready for handover | `SERVICE` or `MANAGER` role |
| POST | `/orders/service/orders/{order_id}/deliver/` | Confirm handover of a READY order and complete it | `SERVICE` or `MANAGER` role |

Checkout body is composed of `items` (`menu_item_id`, `quantity`, optional `addons` with `addon_id` and `quantity`) and optional `customer_note`. The backend recalculates all prices. Reusing an idempotency key with a different payload is rejected. Kitchen cannot complete/deliver an order; the aggregate Order becomes READY when all items are READY, and Service confirms the final handover.

## Payments — ZarinPal

| Method | Path | Purpose | Access |
|---|---|---|---|
| POST | `/payments/{payment_id}/request/` | Create or resume a ZarinPal payment attempt and return payment URL | Owning authenticated customer |
| GET | `/payments/zarinpal/callback/` | Receive browser/provider return (`Authority`, `Status` query parameters), verify payment server-side, and redirect to frontend result | Public callback; provider authority is resolved and verified server-side |

The callback is a ZarinPal GET return route, not a generic `/webhooks/{provider}/` endpoint. A browser redirect alone is never treated as proof of payment.

## Not currently registered

The following routes appeared in older design drafts but were not found in the current Django URL configuration. Do not build clients against them yet:

- `/customers/me/`
- `/orders/{order_id}/invoice/`
- `/orders/{order_id}/cancellation-requests/`
- `/payments/webhooks/{provider}/`
- `/payments/{payment_id}/status/`
- Separate kitchen order-detail route under `/staff/kitchen/`
- Any Refund API route

CancellationRequest and Refund are not implemented as runtime models. See the [implementation status](../02-requirements/implementation-status.en.md).
