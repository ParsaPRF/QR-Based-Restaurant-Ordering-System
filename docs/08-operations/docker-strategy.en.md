# Docker Strategy

## 1. Goal

Docker Compose provides the repeatable local MVP environment for the modular monolith. It runs the database, temporary Redis storage, Django backend, and built React frontend. This is a development/demo setup, not a production deployment specification.

## 2. Current Compose Topology

The active Compose file is `infra/docker/compose.yaml`. It defines four services:

| Service | Image / build | Responsibility | Network exposure |
|---|---|---|---|
| `db` | `postgres:17.12-alpine` | Persistent PostgreSQL database | Host port defaults to `127.0.0.1:5434`; container port `5432` |
| `redis` | `redis:8.6.10-alpine` | Temporary OTP state and rate-limit counters | Internal Compose network only; no host port is published |
| `backend` | `backend/Dockerfile`, image `qr-restaurant-backend:local` | Django, DRF, admin, API, migrations, and static collection | Port `8000` is exposed to the Compose network; no host port is published |
| `frontend` | `frontend/Dockerfile`, image `qr-restaurant-frontend:local` | Production build of the React app served by Nginx | Host port defaults to `127.0.0.1:8080`, mapped to container port `80` |

The backend waits for healthy PostgreSQL and Redis services. The frontend waits for the backend health check. Redis is not exposed directly to the host in this Compose configuration.

## 3. Persistent and Temporary Data

The Compose file declares three named volumes:

- `postgres_data` stores PostgreSQL data persistently.
- `media_data` stores uploaded media and is shared with the frontend as read-only content.
- `static_data` stores collected Django static files and is shared with the frontend as read-only content.

Redis is deliberately started with RDB snapshots and AOF disabled. It is used for temporary authentication challenges and rate-limit state, not as a durable business-data store. Restarting or recreating Redis can invalidate active OTP challenges and reset temporary rate-limit counters.

## 4. Environment and Network Configuration

- The backend receives container environment variables from `.env.docker`.
- Compose interpolation also uses the shell environment or the Compose `.env` file. In particular, `FRONTEND_BASE_URL` is mapped into the backend container and defaults to `http://localhost:8080`.
- `APP_PORT` controls the frontend host port; `DOCKER_DB_PORT` controls the PostgreSQL host port.
- By default, both published host ports are bound to `127.0.0.1`. This keeps them local to the host machine.
- The frontend URL embedded in a table QR must be reachable from the customer's device. For phone scanning, set `FRONTEND_BASE_URL` to a reachable LAN/public address and change the frontend port binding from loopback to an appropriately restricted network interface. Configure the host firewall as well. A value containing `localhost` will point to the phone itself when opened on a phone.
- After changing the base URL, generate a new QR code so its encoded URL matches the new address.

Never commit `.env`, `.env.docker`, or real credentials. Example environment files must contain placeholders only. Do not expose PostgreSQL, Redis, or Django Admin directly to the public internet as part of this demo configuration.

## 5. Rebuilding Application Images

The backend Dockerfile copies `backend/` into the image and installs packages from `backend/requirements.txt`. The Compose service does not bind-mount the backend source tree. Therefore, backend source changes, admin templates, or dependency changes require an image rebuild and container recreation; restarting the old container is not sufficient.

From the repository root, rebuild the backend with:

```powershell
docker compose -f infra/docker/compose.yaml up -d --build backend
```

The frontend is also built into its Docker image. Rebuild it after frontend source or build-configuration changes:

```powershell
docker compose -f infra/docker/compose.yaml up -d --build frontend
```

The backend container startup command runs migrations and collects static files before starting Gunicorn. Review logs and health status after rebuilding.

## 6. Redis and OTP Rules

Redis supports temporary OTP challenge state and rate limiting. The OTP workflow uses short-lived challenge data, digest-based verification, cooldowns, and atomic rate-limit operations. Raw OTP values and raw table QR/session tokens must not be written to logs or persistent storage.

If Redis is unavailable, the OTP workflow fails closed with a controlled service error; PostgreSQL is not a fallback for temporary OTP state. Redis is not selected as a Celery broker. Celery worker and beat services are not part of the current Compose setup and must not be added without a demonstrated background-job requirement and a separate design decision.

## 7. Operational Commands

Run these commands from the repository root:

```powershell
docker compose -f infra/docker/compose.yaml ps
docker compose -f infra/docker/compose.yaml logs --tail=100 backend
docker compose -f infra/docker/compose.yaml logs --tail=100 frontend
```

Use the [Table QR Admin Runbook](table-qr-admin-runbook.en.md) for QR generation, download, rotation, and customer-device connectivity checks.

## 8. Production Boundary

The current Compose file is intended for local development and demonstration. Production still requires a separately reviewed network topology, TLS termination, secret management, database backup/restore, Redis access controls and monitoring, application security settings, and deployment/rollback procedures.
