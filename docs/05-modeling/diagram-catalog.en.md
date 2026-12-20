# Diagram Catalog and Relationship Guide

Diagrams in this repository are maintained as Mermaid source inside Markdown. They are explanatory models and may include future concepts; use the implementation-status matrix and Django migrations to distinguish current schema from proposals.

| Area | Main document | Purpose |
|---|---|---|
| Architecture | `docs/04-architecture/architecture-overview.en.md` | Current runtime components and module boundaries |
| Project structure | `docs/04-architecture/project-structure.en.md` | Actual repository layout and future modules |
| Unified class view | `docs/05-modeling/class-diagrams.en.md` | Implemented core entities vs conceptual future classes |
| Domain model | `docs/05-modeling/domain-model.en.md` | Current entities and relationships |
| Ingredients and add-ons | `docs/05-domain-model/catalog-ingredients-and-addons.en.md` / `.fa.md` | Ingredient composition, MenuItemIngredient, MenuItemAddon, and public catalog representation |
| ERD | `docs/05-modeling/erd.en.md` | Implemented relational entities and absent future models |
| Order lifecycle | `docs/05-modeling/status-lifecycle.en.md` | Current Order/OrderItem/Payment states and future cancellation/refund |
| Management class design | `docs/05-modeling/management-class-design.en.md` | Dashboard classes, DTO, and Domain API boundaries |
| Management panel design | `docs/06-system-design/management-panel-design.en.md` | React pages, authentication, APIs, and manager access flow |
| Components | `docs/06-system-design/component-diagrams.en.md` | Current request paths and component ownership |
| Workflows | `docs/06-system-design/workflows.en.md` | QR, OTP, checkout/payment, kitchen operations |

Do not treat a conceptual class diagram as a migration plan. Confirm the current code in `backend/apps/*/models.py`, `urls.py`, and `migrations/`.
