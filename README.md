# MeterMate — Electricity billing

MeterMate is a responsive electricity-billing workspace for landlords. It uses a React/Vite frontend, a Python FastAPI backend, and MySQL for properties, tenants, the current per-unit rate, meter readings, balances, and bill history. The starter rate is ₹13 per unit. Each saved bill preserves the tenant/property labels, date, previous and present readings, units, rate, electricity charge, previous due, total payable, and payment status used when it was created. Bills can be downloaded as a PDF or PNG.

## Architecture

- `frontend/src/` contains the React interface, relative `/api` client, billing helpers, theme preference, and PDF/PNG export.
- `backend/app/` contains the FastAPI API and SQLAlchemy persistence models; `backend/alembic/` contains the versioned MySQL migrations.
- `requirements.txt` and `backend/requirements-dev.txt` pin Python dependencies. `package.json`, `pnpm-lock.yaml`, and `pnpm-workspace.yaml` pin the React/Vite dependency graph and install-script policy.
- The day/night preference is saved in the browser; rental and billing records are saved in MySQL.

Deployment-specific files and the hosted deployment declaration have been removed at your request. The application source and its dependencies remain; you can add deployment files and hosting configuration for your preferred setup.

## MySQL and environment variables

The Manus project already has its managed MySQL database enabled, and the committed Alembic migration creates the application tables. In the managed Preview, the platform supplies `DATABASE_URL` to the backend process. For local development, copy `.env.example` to `.env` and replace the example value with a MySQL connection URL for a database you control. The Python backend reads the project-root `.env` file when present, but an environment variable supplied by the platform takes precedence. The actual `.env` is ignored by Git; never put a real database URL in frontend settings or commit it.

The app requires `DATABASE_URL` to start. A local database must exist and have the committed Alembic migrations applied before the API is used.

## Preview and local development

In the managed Preview, the platform starts Vite on port 3000 and FastAPI on the declared API endpoint, port 8000. Vite proxies the browser's relative `/api` calls to FastAPI. The API startup runs `alembic upgrade head`; versioned migrations apply only unapplied revisions.

For a separate local environment, create and fill `.env` as described above, then install dependencies and apply migrations:

```sh
cp .env.example .env
corepack enable
corepack prepare pnpm@11.25.0 --activate
pnpm install --frozen-lockfile
python3 -m venv .venv
.venv/bin/pip install -r backend/requirements-dev.txt
PYTHONPATH=backend .venv/bin/alembic -c backend/alembic.ini upgrade head
```

Run the API and frontend in separate terminals:

```sh
PYTHONPATH=backend .venv/bin/uvicorn app.main:app --app-dir backend --host 0.0.0.0 --port 8000 --reload
pnpm dev --host 0.0.0.0 --port 3000 --strictPort
```

Managed development and any later published instance use the same managed MySQL database. Tests use an in-memory SQLite database; do not point experiments at the managed database unless you intend to change its records.

## Test

```sh
pnpm test
.venv/bin/pytest -q backend/tests
.venv/bin/python -m compileall -q backend/app backend/alembic
pnpm build
```

## Existing browser data and backups

The older version kept its data in browser `localStorage`, which a server cannot read from a different browser profile or device. When MeterMate is opened in the same browser/origin, it offers to merge validated records from the legacy `metermate-data-v1` key into MySQL and leaves the browser copy untouched. Otherwise, use **Settings → Restore / import JSON** with a version-1 MeterMate backup file.

The recommended **Merge new record IDs** mode imports records with new IDs and skips duplicates without replacing database records; when the database is empty it also applies the backup's rate. **Replace all database records** requires explicit confirmation and replaces properties, tenants, the rate, and bills. Use **Settings → Download backup** to export current database records to a JSON file before a restore.

## Privacy and access

The app has no application-level login. Keep the hosted project private to its owner; do not make it public or share the API unless you first add suitable authentication and access controls. Treat exported backup files and `.env` as private records.

## Bill calculation

```text
units consumed = present meter reading − previous meter reading
electricity charge = units consumed × per-unit rate
total payable = electricity charge + previous due
```

The initial per-unit rate is ₹13 and is adjustable in Settings. Rate and currency amounts use two decimal places. A present reading lower than its previous reading is rejected. Each bill stores the rate snapshot used for its calculation, so changing the settings rate does not rewrite old bills.
