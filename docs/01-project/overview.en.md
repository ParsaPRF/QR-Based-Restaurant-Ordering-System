# Project Overview - Current Snapshot

**Reference:** `main@5876477`, 2026-12-22. See the detailed [Persian project overview](overview.fa.md) and [Product Presentation](../10-portfolio/product-presentation.fa.md).

This web application digitizes in-restaurant ordering with QR table entry, public menu browsing, phone OTP authentication, cart, server-validated checkout, payment verification, kitchen preparation and service handover. The Manager portal currently covers Dashboard, Catalog, AddOns, Staff, Tables/QR and restaurant settings.

Roles: `CUSTOMER`, `KITCHEN`, `SERVICE`, and `MANAGER`. The backend uses Python, Django REST Framework, PostgreSQL and Redis; the frontend uses React and Vite. Docker Compose runs the local demo with Nginx serving the frontend build and proxying API traffic to the backend.

This snapshot is an MVP/portfolio candidate, not production-ready. Full manual UI QA, real Kavenegar/ZarinPal verification and Production hardening remain outstanding.
