# Payments Class Design — Current Implementation

## `Payment`

OneToOne with `Order`. Stores internal amount as whole-Toman Decimal, `currency="TOMAN"`, status, provider, paid timestamp and audit timestamps. A Payment is created with the Order during Checkout.

## `PaymentAttempt`

Each provider initiation/retry is a separate row linked to the same Payment. It stores attempt number, idempotency key, provider (`zarinpal`), Authority, provider reference, provider amount/unit, status, redacted request/response data and verification time.

Current attempt states: `INITIATED`, `REDIRECTED`, `VERIFYING`, `SUCCESS`, `FAILED`, `UNKNOWN`.

## ZarinPal adapter — implemented

- REST API v4 request and Verify operations.
- Sandbox/Production endpoints are selected from settings.
- Internal whole-Toman amount is converted to Rial at the adapter boundary (factor 10).
- Callback return is matched to the stored provider Authority and verified server-to-server.
- Successful verification updates Payment/Order state; browser Return alone cannot mark payment successful.
- `UNKNOWN` transport outcomes are not blindly retried.

## Not implemented

There is no `Refund` model, refund request/verify operation, refund callback, or refund API. The full-refund conceptual design in earlier drafts is a future requirement, not a current Payment feature. Real Sandbox and Production credentials/transactions require external verification.
