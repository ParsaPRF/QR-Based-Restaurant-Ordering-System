# Requirements

This section is the product-requirement reference. `FR`, `BR`, and `NFR` identifiers describe expected product behavior and quality constraints; they do **not** prove that the behavior is already implemented.

## Status meanings

- `Confirmed`: a product rule or requirement has been accepted.
- `Proposed`: a candidate requirement that still needs approval.
- `TBD`: a product or policy decision is unresolved.

Implementation state is tracked separately in [Implementation Status](implementation-status.en.md): `Implemented`, `Partially implemented`, `Not implemented`, `Pending external verification`, or `Design only`.

## Files

- `functional-requirements.en.md` / `.fa.md`: expected system behavior.
- `business-rules.en.md` / `.fa.md`: domain rules independent of UI/technology.
- `non-functional-requirements.en.md` / `.fa.md`: security, integrity, reliability, performance, and maintainability.
- `use-cases.en.md` / `.fa.md`: actor interaction scenarios.
- `implementation-status.en.md` / `.fa.md`: comparison of these requirements with the current source code.

Do not change a requirement to `Confirmed` merely because code exists, and do not mark a confirmed product requirement as implemented without code/tests evidence.
