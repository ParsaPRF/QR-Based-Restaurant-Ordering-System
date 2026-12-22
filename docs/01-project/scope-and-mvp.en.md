# Project Scope and MVP - Current Snapshot

**Reference:** `main@5876477`, 2026-12-22. See the [current Persian scope](scope-and-mvp.fa.md) and [implementation matrix](../02-requirements/implementation-status.fa.md).

The MVP covers dine-in QR ordering, public catalog, OTP authentication, table sessions, cart/checkout, server-side payment verification, customer order tracking, Kitchen preparation, Service handover, and a React Management portal. The Manager UI includes Dashboard, Catalog/AddOns, Staff, Tables/QR, and Restaurant Settings.

Not implemented or incomplete: manager order search, full Ingredient CRUD in React Management, Cancellation/Refund, automatic pending-payment expiry/reconciliation, independent notification history, full customer profile/loyalty features and production hardening. The current Docker Compose setup is a local HTTP demo, not a production deployment.
