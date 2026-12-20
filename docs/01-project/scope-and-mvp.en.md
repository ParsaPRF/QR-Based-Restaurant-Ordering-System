# Project Scope and MVP

## Product scope

The MVP is a dine-in QR ordering workflow: public menu with active ingredient details, table identification, verified customer account, cart, checkout/payment, customer order tracking, Kitchen preparation, and Service handover. Operational roles are enforced by backend permissions. Managers use Django Admin for administration in the current version.

## Included and implemented

- Public menu and food detail, including active ingredient details.
- QR/manual table identification and expiring TableSession.
- Customer OTP account and refreshable login session.
- Cart with optional add-ons and independent add-on quantities.
- Backend price/availability validation, price snapshots and idempotent Checkout.
- ZarinPal payment initiation and server-side Verify implementation.
- Customer order history/details.
- Paid kitchen queue and per-item preparation status.
- Service handover queue; `SERVICE` and `MANAGER` can complete an order only after all items are READY.
- Operational roles `CUSTOMER`, `KITCHEN`, `SERVICE`, and `MANAGER`, enforced by role-specific API permissions.
- Catalog, tables/QR, and restaurant-settings administration in Django Admin.

## Product requirements that remain unimplemented

- Cancellation request/review and Refund lifecycle.
- Automatic expiration/reconciliation of pending-payment orders.
- Fine-grained management permissions for individual catalog/table/settings operations; current operational Kitchen/Service role gates are implemented.
- Full React management portal.
- Independent notification-delivery history and order-ready messaging.

## Current constraints

- Dine-in only; no delivery or reservation.
- One common opening/closing time for all days; overnight windows are rejected.
- No inventory/procurement, loyalty system, service fee, or partial refund.
- No mandatory WebSocket; current status updates use REST polling.
- Docker setup is local demo, not production.

The authoritative feature-by-feature implementation state is [Implementation Status](../02-requirements/implementation-status.en.md). Product scope and implementation maturity must be read separately.
