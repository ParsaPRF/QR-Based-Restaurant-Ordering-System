# Customer Access Class Design — Current Implementation

## `identity.User` — implemented

Custom Django `AbstractUser` with:

- `phone_number`: required, unique, validated E.164-style identifier; `USERNAME_FIELD`.
- `phone_verified_at`: timestamp set after successful OTP verification.
- `token_version`: integer generation used to invalidate previously issued JWTs.
- `staff_role`: `CUSTOMER`, `KITCHEN`, `SERVICE`, or `MANAGER`; the value is checked by operational DRF permission classes.
- Standard Django fields, groups, permissions, `is_staff`, and `is_superuser` remain available.

## OTP challenge — Redis state, not a Django model

The Customer Auth services generate a six-digit cryptographically random OTP. Only a keyed HMAC digest is stored in Redis, with a 120-second TTL. Verification is single-use and atomic through a Redis Lua script. Maximum verification attempts per challenge: 5.

Rate limits: 5 requests per phone per 15-minute fixed window; 50 per IP per 15-minute fixed window; 60-second phone cooldown. Redis server time is used for fixed-window calculation. Redis unavailability fails closed.

## JWT session lifecycle — implemented

- Access token lifetime: 10 minutes; kept in frontend memory only.
- Refresh token lifetime: 7 days; sent in an HttpOnly cookie.
- Refresh rotation and SimpleJWT blacklist are enabled.
- Both token types carry the user's `token_version`.
- `RevocationAwareJWTAuthentication` checks JTI revocation and token version.
- Current-device logout revokes the presented access JTI and blacklists a valid refresh token belonging to the same user.
- Logout-all increments `token_version` and invalidates prior sessions.
- CSRF token is retrieved from the CSRF endpoint and sent in `X-CSRFToken` for auth POST requests.

## Table session is a separate context

`tables.TableSession` identifies the active table context. It has a token digest, active/expired/revoked status, expiry, and optional customer relation. The raw token is held in frontend `sessionStorage` and sent in `X-Table-Session`. OTP verification attaches the customer to the session. A session attached to another customer cannot be reassigned.

## Remaining gaps

- OTP challenges and resend/rate-limit state are not persisted as relational audit records.
- Customer logout backend APIs exist, but no customer logout control was found in the current UI.
- Staff uses the same OTP authentication flow as customers; there is no separate staff credential system. Operational authorization is implemented through `staff_role`, `IsKitchenStaff`, and `IsServiceStaff`. Fine-grained management CRUD permissions remain outside the current implementation.
