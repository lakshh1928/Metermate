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
- [x] **Phase 2: Kubernetes Deployment (`k3s`)** (Namespace, ConfigMap/Secrets, Retain StorageClass & PVC, MySQL StatefulSet, Backend/Frontend Deployments, `initContainers`, Traefik Ingress, Backup CronJob template)
- [x] **Phase 3: CI/CD Pipeline (GitHub Actions)** (Automated frontend & backend tests, Docker Hub commit-SHA image builds, CI-injected K8s Secrets, `self-hosted` rolling deploy to `k3s`)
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

---

## Phase 2: Kubernetes Deployment (`k3s`) (Completed)

Deployed on a resource-constrained Ubuntu server (`k3s`, ~1.8 GB RAM) using Docker Hub images (`l4ksh1928/mm-fe:latest`, `l4ksh1928/mm-be:latest`).

### What Was Implemented
1. **Isolation & Configuration (`k8s/namespace.yml`, `k8s/configmap.yml`, `k8s/secret-example`)**:
   - Dedicated `metermate` namespace.
   - Non-sensitive MySQL variables in `metermate-configmap`; sensitive credentials (`MYSQL_PASSWORD`, `DATABASE_URL`) in gitignored `k8s/secret.yml` with `k8s/secret-example` as a sanitized template.
2. **Persistent Database & Data Protection (`k8s/storageclass.yml`, `k8s/pvc.yml`, `k8s/db.yml`)**:
   - Custom `StorageClass` (`metermate-storage`) using `rancher.io/local-path` with `reclaimPolicy: Retain` so data survives accidental PVC deletion.
   - `1Gi` `PersistentVolumeClaim` (`metermate-pvc`) mounted at `/var/lib/mysql`.
   - `StatefulSet` (`db`) + headless `Service` (`db:3306`), `--performance-schema=OFF` and `512Mi` memory limit for low-RAM efficiency, and `mysqladmin ping` `readinessProbe`.
   - Daily `mysqldump` backup `CronJob` template (`k8s/bckup-cronjob.yml.example`).
3. **Application & Routing (`k8s/backend.yml`, `k8s/frontend.yml`, `k8s/ingress.yml`)**:
   - Backend `Deployment` + `ClusterIP` `Service` (`backend:8000`) with a `busybox:1.36` `initContainer` (`wait-for-db`) polling `nc -z db 3306` before FastAPI/Alembic starts.
   - Frontend `Deployment` + `ClusterIP` `Service` (`nginx:80`).
   - Traefik `Ingress` (`metermate-ingress`) routing `/api` directly to `backend:8000` and `/` to `nginx:80`.

### Key Issues Diagnosed & Resolved
1. **Backend Startup Crash / Init Deadlock**:
   - *Cause:* Simultaneous pod startup caused Alembic to run before MySQL booted; placing `wait-for-db` on `db` caused a self-wait deadlock.
   - *Fix:* Placed `initContainers: wait-for-db` inside `k8s/backend.yml` so `backend` waits cleanly for `db:3306`.
2. **504 Gateway Timeout After Service Recreation**:
   - *Cause:* Nginx caches `upstream backend:8000` DNS once at startup; recreating `service/backend` changed its ClusterIP while Nginx kept calling the dead IP.
   - *Fix:* Configured Traefik `Ingress` (`k8s/ingress.yml`) to route `/api` directly to `backend:8000` using live Kubernetes Endpoints.

### Quick Start (Kubernetes / `k3s`)

1. **Create the Secret from the template:**
   ```bash
   cp k8s/secret-example k8s/secret.yml
   # Edit k8s/secret.yml with your real MYSQL_PASSWORD and DATABASE_URL
   ```

2. **Apply the namespace first, then the remaining manifests:**
   ```bash
   kubectl apply -f k8s/namespace.yml
   kubectl apply -f k8s/
   ```

3. **Verify pods and health:**
   ```bash
   kubectl get pods,svc,ingress -n metermate
   curl -i http://localhost/api/health
   ```

---

## Phase 3: CI/CD Pipeline (GitHub Actions) (Completed)

Automated end-to-end pipeline in `.github/workflows/ci-cd.yml` triggered on pushes to `main` (ignoring `*.md` and `docs/**` via `paths-ignore`).

### What Was Implemented
1. **Job 1 — `Test` (`ubuntu-latest`)**:
   - Runs Node.js frontend unit tests (`node --test tests/billing.test.mjs`).
   - Installs backend dependencies (`backend/requirements-dev.txt`) and runs FastAPI/SQLAlchemy integration tests (`pytest backend/tests/test_api.py`).
2. **Job 2 — `Build` (`ubuntu-latest`, `needs: Test`)**:
   - Authenticates to Docker Hub via GitHub Secrets (`DOCKER_USERNAME`, `DOCKER_PASSWORD`).
   - Builds and pushes immutable commit-SHA tagged images (`l4ksh1928/mm-be:${{ github.sha }}`, `l4ksh1928/mm-fe:${{ github.sha }}`) on GitHub's cloud runner to save RAM on the Ubuntu home server.
3. **Job 3 — `Deploy` (`self-hosted`, `needs: Build`)**:
   - Applies Kubernetes manifests (`k8s/namespace.yml`, then `k8s/`).
   - Injects `metermate-secret` idempotently from GitHub Secrets (`MYSQL_PASSWORD`, `DATABASE_URL`) using `--dry-run=client -o yaml | kubectl apply -f -` (zero secrets stored in Git).
   - Updates `metermate-backend` and `metermate-nginx` with `kubectl set image` and verifies rollout completion via `kubectl rollout status`.
4. **Server Maintenance (`clean.sh`)**:
   - Safe disk cleanup script pruning unused Docker build cache, unused `k3s` images (`k3s crictl rmi --prune`), and old system logs without deleting database volumes.

### Key Issues Diagnosed & Resolved
1. **Backend Test Path Error (`requirements-dev.txt`)**:
   - *Cause:* `-r ../requirements.txt` resolved relative to `backend/` (pointing to repo root) when invoked from root.
   - *Fix:* Updated to `-r requirements.txt`.
2. **MySQL Readiness Probe & Credential Mismatch**:
   - *Cause:* Unquoted `-p$MYSQL_PASSWORD` in `k8s/db.yml` triggered `Enter password:` on special/whitespace characters, and an extra character in a GitHub Secret caused `Access denied (1045)`.
   - *Fix:* Switched readiness check to `MYSQL_PWD="$MYSQL_PASSWORD" mysqladmin ping` and aligned `MYSQL_PASSWORD` and `DATABASE_URL` secrets.
3. **Immutable PVC `StorageClassName` Conflict**:
   - *Cause:* Existing `local-path` PVC could not be patched in-place to `metermate-storage`.
   - *Fix:* Recreated the PVC once under `metermate-storage` (`Retain`).

### Application Features Shipped & Verified Through CI/CD
- **Multi-user Authentication:** Account registration/login (`scrypt` password hashing + session tokens) isolating properties, tenants, bills, and rates per user.
- **Full & Partial Bill Settlement:** Record full or custom partial payments; unpaid remainders automatically carry into `Previous due` on the next bill.
- **Tenant Profile & Bill Management:** Per-tenant bill history view, add-on/penalty charges (Alembic migrations `0002` & `0003`), bill edit/delete with balance rollback, mobile-responsive UI, and readable PNG/PDF slip export.

