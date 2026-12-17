# Project Scope and MVP

## Product scope

The MVP is a dine-in QR ordering workflow: public menu, table identification, verified customer account, cart, checkout/payment, customer order tracking, and basic kitchen preparation. Managers use Django Admin in the current version.

## Included and implemented

- Public menu and food detail.
- QR/manual table identification and expiring TableSession.
- Customer OTP account and refreshable login session.
- Cart with optional add-ons and independent add-on quantities.
- Backend price/availability validation, price snapshots and idempotent Checkout.
- ZarinPal payment initiation and server-side Verify implementation.
- Customer order history/details.
- Paid kitchen queue and per-item preparation status.
- Catalog, tables/QR, and restaurant-settings administration in Django Admin.

## Product requirements that remain unimplemented

- Cancellation request/review and Refund lifecycle.
- Automatic expiration/reconciliation of pending-payment orders.
- Fine-grained staff roles/permissions and separate manager workflows.
- Full React management portal.
- Independent notification-delivery history and order-ready messaging.

## Current constraints

- Dine-in only; no delivery or reservation.
- One common opening/closing time for all days; overnight windows are rejected.
- No inventory/procurement, loyalty system, service fee, or partial refund.
- No mandatory WebSocket; current status updates use REST polling.
- Docker setup is local demo, not production.

The authoritative feature-by-feature implementation state is [Implementation Status](../02-requirements/implementation-status.en.md). Product scope and implementation maturity must be read separately.
