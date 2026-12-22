# Architecture Decision Records

| ADR | Decision | Status |
|---|---|---|
| 0001 | Modular Monolith | Accepted |
| 0002 | React + Django/DRF + PostgreSQL | Accepted |
| 0003 | Payment verification before kitchen visibility | Accepted |
| 0004 | Polling for MVP order status | Accepted / implemented |
| 0005 | Persistent customer account with OTP | Accepted / implemented |
| 0006 | Toman internal unit and gateway adapter | Accepted; ZarinPal adapter implemented |
| 0007 | Custom Django User model | Accepted / implemented |
| 0008 | Redis for OTP and rate limiting | Accepted / implemented |
| 0009 | React management portal and backend Management boundary | Accepted and implemented in `main@5876477`; see current panel design for remaining scope |

## Open decisions

- Fine-grained least-privilege permissions for management CRUD operations and the full React management portal. Operational handover authority is implemented: `SERVICE` and `MANAGER`.
- Cancellation eligibility and Refund lifecycle/provider support.
- Pending-payment expiry and unknown-payment reconciliation policy.
- Production deployment, observability, backup/restore and retention.
- Whether polling is sufficient at expected usage.

Customer JWT/Refresh behavior and the ZarinPal Request/Verify adapter are implemented; they are not open provider/token-selection decisions. A real Sandbox transaction still requires external credentials and verification.
