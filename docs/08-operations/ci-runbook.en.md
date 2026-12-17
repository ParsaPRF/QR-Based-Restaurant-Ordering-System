# Continuous Integration Runbook

The repository CI workflow is defined in `.github/workflows/ci.yml` and runs on pushes to `main`, `feature/**`, `fix/**`, `docs/**`, and on pull requests targeting `main`.

## Backend job

- Python 3.13
- PostgreSQL service and Redis service
- Install `backend/requirements.txt`
- `python manage.py check`
- `python manage.py makemigrations --check --dry-run`
- `python manage.py test`

CI-only Django/DB/Redis secrets are ephemeral test values and must never be copied into a real `.env`.

## Frontend job

- Node.js 22
- `npm ci`
- `npm run lint`
- `npm run build`

## Local equivalent

Use the commands in the root README or run the backend checks inside the Compose backend container. External live SMS/payment transactions are not part of CI; run Sandbox acceptance tests separately.
