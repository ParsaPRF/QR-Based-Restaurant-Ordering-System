# Money and Payment Gateway Design — Current Implementation

- **Internal unit:** Toman (`TOMAN`), whole amounts only.
- **Storage/calculation:** Decimal, no float and no fractional Toman.
- **Order/Payment:** one logical Payment per Order; retries use PaymentAttempt.
- **Provider:** ZarinPal REST API v4 adapter implemented.

## Internal amount contract

Catalog, Checkout, Order snapshots and Payment amounts use whole-Toman Decimal values. The backend calculates the total from current item/add-on prices; client totals are not trusted. API money fields are serialized as numeric strings with `currency: "TOMAN"`.

## Provider boundary

The ZarinPal adapter handles Request and Verify. ZarinPal expects Rial, so the adapter sends Toman × 10. The exact provider amount and unit are stored on PaymentAttempt. Provider network calls are made after the order/payment transaction commits; an unknown transport outcome is not automatically retried.

## Callback behavior

The current route is `GET /api/v1/payments/zarinpal/callback/`. Backend finds the attempt by provider Authority and verifies with ZarinPal server-to-server. Browser Return alone does not prove payment success. A verified successful payment is required before the order enters the kitchen queue.

## External verification not implied

Mock tests exercise the adapter/API paths. A real Sandbox transaction requires a valid merchant ID and must be run separately. Production credentials and account readiness are not confirmed by source code alone.

## Refunds

No Refund model/API/adapter operation exists in the current code. Full refund is a planned product requirement, not an implemented capability.
