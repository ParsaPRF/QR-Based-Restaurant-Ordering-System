# ADR-0005: Persistent Customer Account with OTP Authentication

- **Status:** Accepted and implemented
- **Date:** 2026-12-17 (implementation details updated)

## Context and decision

The verified mobile number identifies a persistent customer account. The first successful OTP verification creates the User; later sign-ins retrieve the same account. Menu browsing is public, while ordering and order history require authentication.

The shared custom User model is `identity.User`, based on Django `AbstractUser`, with a unique phone number and `phone_verified_at`.

## Implemented OTP policy

- Six-digit cryptographically random code.
- Redis challenge TTL: 120 seconds.
- Single-use verification, maximum 5 attempts.
- Resend cooldown: 60 seconds.
- Phone limit: 5 requests/15 minutes; IP limit: 50 requests/15 minutes.
- Atomic Redis Lua scripts; fail closed if Redis is unavailable.
- Only an HMAC digest of OTP is stored in Redis.

## Implemented token/session policy

- Access JWT: 10-minute lifetime, stored only in frontend memory.
- Refresh JWT: 7-day lifetime, set as HttpOnly cookie.
- Refresh rotation and blacklist are enabled.
- Both token types carry `token_version`; access authentication also checks revoked JTI records.
- Current-session logout revokes access JTI and the matching valid refresh token.
- Logout-all increments token version to invalidate prior sessions.
- Auth POST requests use CSRF cookie/token.
- Table context is separately maintained in `TableSession`; OTP attaches the customer to it.

## Consequences and remaining work

A valid refresh cookie restores authentication after reload/Access expiry without persisting the Access JWT in localStorage. The backend logout APIs exist; a customer-facing logout control is not present in the current frontend. Staff reuses the same OTP flow. The shared `identity.User.staff_role` field defines `CUSTOMER`, `KITCHEN`, `SERVICE`, or `MANAGER`; `IsKitchenStaff` and `IsServiceStaff` enforce operational access. Django `is_staff` controls Django Admin only. Fine-grained permissions for management CRUD operations remain future work.
