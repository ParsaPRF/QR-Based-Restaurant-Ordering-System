# ADR-0006: Toman Internal Unit and Payment Gateway Adapter

- **Status:** Accepted and implemented for internal amounts and ZarinPal Request/Verify adapter
- **Date:** 2026-12-17 (provider implementation recorded)

## Decision

1. Toman is the internal unit for all menu, order, and payment amounts.
2. Internal amounts use Decimal fields with zero decimal places; negative and fractional Toman values are not accepted.
3. API money values are numeric strings with `currency: "TOMAN"`.
4. Each Order has one logical Payment; retries are PaymentAttempt rows.
5. Provider-specific amount conversion occurs only in the adapter.
6. Provider amount and unit are persisted on PaymentAttempt.
7. ZarinPal REST API v4 is the currently integrated provider. Its adapter converts Toman to Rial at a factor of 10 and supports Sandbox/Production URL configuration.

## Verification boundary

The code includes Request and server-side Verify operations plus a GET callback route. The repository has mocked gateway tests. A real transaction with valid Sandbox merchant credentials has to be tested separately. Production credentials and account readiness are not implied by the presence of the adapter.

## Not implemented

Refund initiation/verification and refund callbacks are not implemented. The full-refund model remains a future requirement.
