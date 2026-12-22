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

The example Docker environment uses `APP_PORT=8080`; the local integration environment described in the current branch used `8082`. Use the actual configured `APP_PORT` in the browser URLs (for example, `http://localhost:8082/api/docs/`). These routes are deliberately registered inside the Django `DEBUG` condition; they are not available when `DJANGO_DEBUG=False` and must not be documented as public production endpoints.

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

## Management API — current runtime (manager-only)

The React manager portal is served under `/management`. Its API namespace is `/api/v1/management/`. Every endpoint listed below requires a Bearer access token for an active account with `staff_role=MANAGER`; the backend enforces the shared `IsManager` permission. A frontend route guard is not an authorization boundary.

Only the dashboard aggregation belongs to the `management` app. Catalog, table, staff, and restaurant-settings API views and write logic remain in their owning domains and are composed by `backend/apps/management/urls.py`.

### Dashboard

| Method | Path | Purpose |
|---|---|---|
| GET | `/api/v1/management/dashboard/` | Read-only operational dashboard counts and restaurant operating state |

The dashboard exposes operational counts and restaurant settings; it does not report revenue.

### Restaurant Settings

| Method | Path | Purpose |
|---|---|---|
| GET, PATCH | `/api/v1/management/settings/` | Read and update brand profile, images, contact details, operating hours, timezone, and order-intake switch |

This endpoint manages the singleton record owned by the `restaurant_settings` domain and is restricted to an active `staff_role=MANAGER` account. Text and operational settings can be sent as JSON; image uploads use `multipart/form-data`. The `clear_logo`, `clear_hero_image`, and `clear_about_image` flags request removal of the corresponding current image. Responses include read-only image URLs and `currently_accepting_orders`. The public `/api/v1/restaurant/public-info/` contract remains public-only and does not expose operational settings.

The backend validates the IANA timezone and requires `opening_time < closing_time`; overnight schedules are not supported in the MVP. `orders_enabled` is the manual order-intake switch. Checkout also requires the current restaurant-local time to be within the configured operating window.

### Catalog

| Method | Path | Purpose |
|---|---|---|
| GET, POST | `/api/v1/management/catalog/categories/` | List or create categories |
| GET, PATCH | `/api/v1/management/catalog/categories/{id}/` | Retrieve or partially update a category |
| GET, POST | `/api/v1/management/catalog/items/` | List or create menu items |
| GET, PATCH | `/api/v1/management/catalog/items/{id}/` | Retrieve or partially update a menu item |

The current Management API also exposes AddOn CRUD at `GET, POST /api/v1/management/catalog/addons/` and `GET, PATCH /api/v1/management/catalog/addons/{id}/`. Menu-item AddOn associations and per-menu-item prices are written through the `addon_links` field when creating/updating a menu item; they are stored on `MenuItemAddon`. Ingredient CRUD is not available in the React Management API and remains managed through Django Admin.

### Staff provisioning and maintenance

| Method | Path | Purpose |
|---|---|---|
| GET, POST | `/api/v1/management/staff/` | List or create `KITCHEN` and `SERVICE` staff accounts |
| GET, PATCH | `/api/v1/management/staff/{user_id}/` | Retrieve or partially update one permitted staff account |

The list supports server-side `search`, `staff_role`, and `is_active` filters with `page` and `page_size` pagination. The create body contains `phone_number`, `first_name`, `last_name`, and `staff_role`; the assignable roles are only `KITCHEN` and `SERVICE`. The API checks phone uniqueness across all `identity.User` records. An existing number returns `409 Conflict`; a customer account is never converted into staff.

A newly provisioned staff account is active and starts with `phone_verified_at=null`. The employee then verifies the pre-provisioned number through the existing OTP flow. PATCH is limited to `first_name`, `last_name`, `staff_role` (`KITCHEN` or `SERVICE`), and `is_active`. Phone number, `is_staff`, `is_superuser`, Django permissions, manager accounts, and the current manager's own account are outside this API. Role or active-state changes revoke previously issued sessions through the user's token-version mechanism. There is no physical-delete operation.

### Tables and QR lifecycle

| Method | Path | Purpose |
|---|---|---|
| GET, POST | `/api/v1/management/tables/` | List tables or create a table (creation also issues its initial access code and QR) |
| GET, PATCH | `/api/v1/management/tables/{table_id}/` | Retrieve a table or update its table number |
| POST | `/api/v1/management/tables/{table_id}/access-code/` | Replace the six-digit manual access code |
| POST | `/api/v1/management/tables/{table_id}/activate/` | Activate a table |
| POST | `/api/v1/management/tables/{table_id}/deactivate/` | Deactivate a table and revoke its active table sessions |
| POST | `/api/v1/management/tables/{table_id}/qr/rotate/` | Issue a new QR token and invalidate the previous token |
| POST | `/api/v1/management/tables/{table_id}/qr/revoke/` | Revoke the QR token for one table |
| POST | `/api/v1/management/tables/qr/revoke-all/` | Revoke every currently stored table QR token |

The table list accepts `search`, `is_active`, `page`, and `page_size`, and returns `count`, `next`, `previous`, and `results`. `ManagementTableRead` includes the table identifier and number, table activation state, `has_qr_code`, `qr_status`, `qr_token_expires_at`, access-code presence, active-session count, and timestamps. `qr_status` is `active`, `expired`, or `inactive`; it describes the QR token itself and is independent from the table's `is_active` flag. An inactive table cannot resolve a QR even if its token has not expired.

Table creation accepts a one-to-three-digit table number and a six-digit `access_code`. It creates the table, stores a hash of the access code, issues a QR token, and returns the table plus one-time `access_code`, `qr_url`, and `qr_code_data_url` values. QR rotation returns the table and new QR URL/image data. Access-code reset returns the table and the new access code only; it does not rotate the QR. The raw access code and QR URL/image are not available from later list/detail responses.

QR tokens are generated with `secrets.token_urlsafe(32)`. Only the SHA-256 digest and `qr_token_expires_at` are stored. The default lifetime is 30 days (`TABLE_QR_TOKEN_TTL_SECONDS=2592000`); the setting must be greater than zero. It is independent of `TABLE_SESSION_TTL_SECONDS` (default 4 hours). QR resolve checks the stored digest and requires `qr_token_expires_at` to be in the future; it then checks that the table is active. Expired and revoked tokens cannot create a new table session.

Migration `tables.0002_restauranttable_qr_token_expires_at` adds the expiry field and assigns the configured default lifetime to QR tokens that existed when the migration ran. Changing the environment setting later affects newly generated/rotated tokens; it does not retroactively change expiry timestamps already stored. Rotate an existing QR to renew it.

Single-table QR revoke, global QR revoke, and QR rotation do not revoke active `TableSession` records. Table deactivation remains a separate operation and does revoke active sessions. Global revoke returns `revoked_count` and `revoked_at`; it does not create replacement QR codes.

### Management pages not yet implemented

`/management/orders` is not implemented and no manager order-search API is registered. The `/management/settings` page and its manager-only read/update API are implemented. The current Management portal also includes Dashboard, Catalog/AddOns, Staff, and Tables/QR.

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
