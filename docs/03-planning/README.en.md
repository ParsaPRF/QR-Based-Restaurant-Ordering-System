# Planning and Delivery Roadmap

## Roadmap status

The P0–P9 sequence below is the original planning baseline, not a list of work that is still waiting to start. It is retained for traceability and annotated with the state visible in `main` at `1cefa35`.

| Phase | Original deliverable | Current state |
|---|---|---|
| P0 — Requirements and scope baseline | FR/BR/NFR/Use Cases | Delivered; maintained in `docs/02-requirements/` |
| P1 — Backend Foundation | Django, DRF, PostgreSQL, settings, health checks | Delivered |
| P2 — Customer Access | OTP Request/Verify and persistent User account | Delivered; shared customer/staff OTP |
| P3 — Catalog | Category, MenuItem, AddOn, ingredients and Admin | Delivered; public ingredient details are also rendered in the customer UI |
| P4 — Tables & Settings | Table/QR, business-hours and order-intake settings | Delivered |
| P5 — Orders & Checkout | Order, OrderItem, snapshots, checkout validation | Delivered |
| P6 — Payments | Payment, PaymentAttempt, verification/callback, idempotency | Implemented in code; real provider-account verification remains external |
| P7 — Kitchen & Tracking | Paid-order queue, item statuses, customer display | Delivered, including Service handover confirmation |
| P8 — Management & Cancellation | Administration, cancellation, and Refund | Partially delivered; Dashboard, Catalog/AddOns, Staff, Tables/QR and Settings are implemented in React Management. Manager Orders, Cancellation and Refund remain unimplemented |
| P9 — Frontend Integration & Hardening | QR-to-order workflow, tests, and failure handling | Core customer/staff flows delivered; production hardening and full React management remain |

## Next Planned Delivery — Management Portal

The current development branch for this feature is `feature/management-panel`. Proposed delivery order:

1. Finalize ADR-0009, class design, API boundaries, and management requirements.
2. Implement the shared `MANAGER` permission and the `management` dashboard app.
3. Add management APIs in their owning Domains: Catalog, Tables, Identity, Orders, and Restaurant Settings.
4. Build manager OTP sign-in, route guards, and the real React layout at `/management`.
5. Add Dashboard, Catalog, Tables, Staff, Orders, and Settings pages.
6. Test positive/negative permissions, API behavior, frontend lint/build, then update implementation status.

This plan does not mean that any of these steps have been implemented yet.

## Historical first vertical slice

The following describes the initial implementation strategy and is kept as project history; it is not the next development task.

### First vertical slice (original recommendation)

To reach executable code quickly, start with a small vertical slice:

1. Start the backend and PostgreSQL.
2. Create the Category and Food models.
3. Return data from a public menu-list API.
4. Run one API/model test for the main path.

Customer OTP and checkout can then be added. This sequence allows the infrastructure and module organization to be tested in practice from the beginning.

### Original criteria for starting implementation

- The MVP scope and actors are clear.
- Payment-before-kitchen and item-level status rules are established.
- The initial Order/Payment model and data ownership are defined.
- The main technology choices are known.
- Non-blocking open details are recorded as TBD.

The complete API contract, UI design, Redis/Celery decision, and all operational policies do not need to be finalized before coding begins.

## Work Management

Break work into small, testable issues. Each PR should state its goal, model/API changes, tests executed, and documentation impact. Branches should be short-lived and focused on one feature or fix.
