# System Workflows - Current Snapshot

**Reference:** `main@5876477`, 2026-12-22. The authoritative current workflow documentation is maintained in [workflows.fa.md](workflows.fa.md).

The current runtime supports: Manager-driven table and QR lifecycle; public QR/manual table session creation; shared OTP/CSRF/JWT authentication; server-validated Checkout with Idempotency; server-side payment verification; Kitchen item preparation; Service handover; management of Catalog/AddOns, Staff, Tables/QR and Restaurant Settings.

The current workflow does not include manager order search, Cancellation/Refund, automatic pending-payment expiry/reconciliation, independent notification history, or full Ingredient CRUD in the React Management UI.
