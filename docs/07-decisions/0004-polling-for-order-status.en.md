# ADR-0004: Use Polling for Order Status in the MVP

- **Status:** Accepted and implemented
- **Date:** 2026-12-17 (status updated)

## Decision

Use REST polling for customer order details and the kitchen queue in the MVP. The current frontend pages refresh at a 5-second interval.

## Consequences

- Simpler than operating WebSocket/SSE infrastructure.
- Status freshness is bounded by the polling interval.
- The current pages clear their intervals on unmount; future optimization should pause polling when the page is hidden and prevent overlapping requests.
- Introduce WebSocket/SSE only after measuring a real operational need and recording a new ADR.
