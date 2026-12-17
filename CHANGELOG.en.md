# Changelog

## [Unreleased] - 2026-12-17

### Added
- Documented the implemented MVP surface separately from planned and unimplemented requirements.
- Added an implementation-status matrix, current API route reference, and end-to-end Docker demo runbook.
- Added a CI workflow for backend checks/tests and frontend lint/build.

### Changed
- Aligned Persian project README, architecture, API, modeling, ADR, and operations documents with the implementation on `main` as of `0c7c699`.
- Documented customer JWT refresh-cookie behavior, CSRF protection, token rotation/revocation, OTP policies, and table-session lifecycle.
- Documented the current ZarinPal adapter and the local Console SMS configuration without claiming that real provider credentials have been tested.
- Clarified that cancellation requests, refunds, detailed staff roles, and pending-payment expiry are not implemented.
- Replaced obsolete branch snapshots and patch-application instructions with current workflows.

### Validation notes
- This documentation package is based on repository source inspection at commit `0c7c6998cbb9588c9b9e874bf375dbf84e5d4ac6`.
- Repository-wide runtime tests and a live ZarinPal/Kavenegar transaction must be run in the developer environment; this documentation update does not claim those external checks.

## [0.4.0-financial-design] - 2026-12-04

### Added
- Fixed Toman as the internal unit for all monetary amounts.
- Defined Decimal-only internal amounts and the Payment Gateway Adapter boundary.
- Added the PaymentAttempt provider amount/unit contract and full-refund MVP design.
