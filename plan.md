# MeterMate implementation plan

## Product and delivery shape

MeterMate is a three-tier electricity-billing application: a React frontend, Python FastAPI backend, and project-managed MySQL database. Properties, tenants, rate settings, meter readings, due balances, and immutable bill snapshots are durable database records. The browser retains only the user's light/dark appearance preference and normal download state; it is no longer the authority for billing data.

### Application structure

- `frontend/src/` contains the React app, API client, billing presentation, and browser-side PDF/PNG export. Vite serves the development UI on port 3000 and proxies `/api` to FastAPI on port 8000.
- `backend/app/` contains the FastAPI routes, SQLAlchemy models, request validation, and MySQL connection pool. `backend/alembic/` contains committed, versioned, additive migrations; `requirements.txt` pins Python runtime dependencies.
- Project-root `.env.example` documents the local MySQL `DATABASE_URL` setting. The real `.env` is ignored by Git; the managed platform supplies its own `DATABASE_URL` without exposing it to the browser.
- `tests/` and `backend/tests/` cover billing arithmetic and API/import behavior. Automated backend verification uses a disposable SQLite database and must not write tenant data to managed MySQL.
- Deployment packaging and hosting configuration are intentionally excluded at the user's latest request; the owner will create those files for their preferred target.

### Durable data and compatibility

A transaction creates each bill using the tenant's saved previous reading, a nonnegative current reading, the current unit rate, and optional previous due. The server calculates and rounds amounts, records a snapshot of readings, rate, tenant/property labels, usage, electricity charge, previous due, total and payment status, updates the tenant's last reading/balance, and marks a prior outstanding bill carried forward. Editing the global per-unit rate changes future bills only; new projects default to ₹13.

The static version's browser data cannot be read by a server or automatically moved between unrelated browser profiles. Support the existing version-1 MeterMate JSON backup, provide a merge/import path that validates records and arithmetic, detect the legacy `metermate-data-v1` browser key when the UI is on the same origin, and require an explicit confirmation before a user chooses full replacement. Exports remain client-side, with PDF and PNG bill-download choices.

### Visual design and interaction

Reuse the calm, compact MeterMate billing-ledger interface and user-supplied visual direction: strong dark-charcoal navigation, warm off-white surfaces, restrained red electricity accents, clear bill tables, and small operational metrics. The design movement is an editorial utility ledger—precise, readable, and reassuring rather than decorative.

- **Core principles:** put the next billing action first; show meter arithmetic before totals; keep tenant/property context attached to every amount; use clear contrast at compact desktop and mobile sizes.
- **Color philosophy:** retain the recognizable charcoal-and-red MeterMate signature, with warm white and muted stone in day mode and deep neutral surfaces in night mode; map success, warning, and error states consistently in both.
- **Layout paradigm:** retain the slim persistent navigation rail, contextual top bar, property summaries, and full-width billing records; collapse navigation and tables cleanly for narrow screens.
- **Signature elements:** the red bolt mark for electricity actions; ledger-like separator rules in readings and bill lines; small status pills for paid, outstanding, and carried-forward bills.
- **Interaction and motion:** use inline arithmetic preview while entering readings, preserve confirmations for destructive property/tenant removal and database restore, give concise save/error feedback, and keep transitions subtle and respect reduced motion.
- **Typography and brand:** use DM Sans for interface copy and Manrope for compact headings and totals; position MeterMate as a clear electricity billing ledger for small property owners—practical, calm, direct.
- **Voice examples:** “A clearer view of your meters.” and “Record a reading once. Get a bill your tenant can understand.”
- **Light/dark mode:** provide a visible day/night toggle and store the selection in local browser preferences so returning to the same browser keeps the selected palette.

### Runtime and privacy boundary

The managed MySQL database is shared by Preview and any future published instance. Migrations are committed and additive, database URLs are read from runtime environment or the ignored root `.env` file and never included in the React bundle, and import/restore operations are transactional. The app has no separate login/account feature in this scope; keep access private unless suitable authentication and access control are added.
