# MeterMate — DevOps Deployment & Infrastructure Project

MeterMate is a 3-tier electricity billing application (**React/Vite + Nginx**, **FastAPI + Alembic**, **MySQL 8.0**) containerized and deployed with production DevOps practices.

---

## Architecture

```
Browser / Phone
      │
      ▼
┌──────────────┐   /api/*   ┌──────────────────┐   TCP:3306   ┌──────────────┐
│    Nginx     │ ─────────▶ │ FastAPI Backend  │ ───────────▶ │  MySQL 8.0   │
│  (Static UI) │            │ (Uvicorn + ORM)  │              │ (Persistent  │
└──────────────┘            └──────────────────┘              │   Volume)    │
                                                              └──────────────┘
```

---

## DevOps Roadmap

- [x] **Phase 1: Containerization & Local Production Stack** (Docker, Multi-stage builds, Nginx reverse proxy, Healthchecks, Secret hygiene)
- [ ] **Phase 2: Kubernetes Deployment (`k3s`)** (Deployments, StatefulSet/PVC for MySQL, ConfigMap/Secrets, Alembic Migration Job, Ingress, Probes)
- [ ] **Phase 3: CI/CD Pipeline (GitHub Actions)** (Automated tests, Dockerfile linting, Trivy vulnerability scans, GHCR image publishing, auto-deploy)
- [ ] **Phase 4: Infrastructure as Code (Terraform)** (Cloud VM / managed DB & networking provisioning)
- [ ] **Phase 5: Observability & TLS** (Prometheus + Grafana metrics, structured logs, HTTPS via Let's Encrypt)

---

## Phase 1: Containerization & Hardening (Completed)

### What Was Implemented
1. **Multi-stage Frontend Image (`Dockerfile`)**:
   - Stage 1 builds the React + Vite bundle using `node:22-alpine` and `pnpm --frozen-lockfile`.
   - Stage 2 copies only `/app/dist` into `nginx:alpine` to keep the runtime image minimal.
2. **Hardened Backend Image (`backend/Dockerfile`)**:
   - `python:3.12-slim` with `PYTHONDONTWRITEBYTECODE=1` and `PYTHONUNBUFFERED=1`.
   - Runs as a dedicated non-root system user (`appuser`) instead of `root`.
   - Executes `alembic upgrade head` on startup before launching Uvicorn on port `8000`.
3. **Reverse Proxy (`nginx.conf`)**:
   - Serves the SPA frontend with `try_files $uri $uri/ /index.html` and long-lived immutable caching on `/assets/`.
   - Proxies `/api/` to `backend:8000` with `X-Real-IP` / `X-Forwarded-*` headers and timeouts.
   - Enables `gzip` compression and hides server version headers (`server_tokens off`).
4. **Orchestration & Healthchecks (`docker-compose.yml`)**:
   - Isolated bridge network (`metermate`) and named persistent volume (`mysql_data`).
   - Startup ordering via `condition: service_healthy`:
     - `db` verified via `mysqladmin ping` (`start_period: 60s`).
     - `backend` verified via `/api/health` (`SELECT 1` DB check).
   - `restart: unless-stopped` on all services; removed hardcoded container names.
5. **Secret & Build Hygiene**:
   - Untracked `.env` from Git and added `.gitignore`, root `.dockerignore`, and `backend/.dockerignore` to keep secrets and local caches out of Git and Docker layers.

### Key Issues Diagnosed & Resolved
1. **Compose Startup Race (`Errno 111: Connection refused`)**:
   - *Cause:* `depends_on: - db` only waits for container start, not MySQL initialization.
   - *Fix:* Added a MySQL `healthcheck` with a 60s `start_period` and gated `backend` on `service_healthy`.
2. **Unconditional MySQL TLS Verification Failure**:
   - *Cause:* `backend/app/database.py` enforced `ssl.create_default_context()` for all MySQL connections, failing against containerized MySQL's self-signed certificate.
   - *Fix:* Updated `_create_engine()` so strict TLS is applied only when `?ssl=...` is present in `DATABASE_URL` or `DB_SSL_REQUIRED=true` is set.

---

## Quick Start (Docker Compose)

1. **Create `.env` from the template:**
   ```bash
   cp .env.example .env
   ```
   Fill in `MYSQL_DATABASE`, `MYSQL_USER`, `MYSQL_PASSWORD`, `MYSQL_RANDOM_ROOT_PASSWORD=yes`, and `DATABASE_URL`.

2. **Build and start the stack:**
   ```bash
   docker compose up -d --build
   ```

3. **Verify health:**
   ```bash
   docker compose ps
   curl -i http://localhost/api/health
   ```

4. **Run automated tests:**
   ```bash
   node --test tests/billing.test.mjs
   ```
