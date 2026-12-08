# Delivery outcomes

- [x] **Use the requested three-tier architecture:** The user-facing frontend is built in React; API and business logic run in Python; persistent property, tenant, settings, and bill records are stored in MySQL rather than app-local storage.
- [x] **Keep billing records durable and migrate prior data safely:** Database tables and migrations are committed and repeatable; normal app reloads use saved MySQL records. The app can export and validate a backup, import a valid MeterMate backup with an explicit replacement confirmation, and can migrate existing browser-exported MeterMate data without silently deleting it.
- [x] **Manage rental properties and tenants:** I can add, view, edit, and remove properties; I can add and manage tenants and associate each tenant with a property.
- [x] **Set the electricity rate:** I can set or update the value per unit; the default is ₹13 per unit; each bill records and uses the rate current when it was created.
- [x] **Calculate a tenant's meter usage and charge:** I can enter a tenant's present/latest meter unit and previous meter unit; the app subtracts the previous unit from the present unit to get units consumed and multiplies units consumed by the per-unit value to calculate the electricity charge.
- [x] **Include outstanding dues in the amount payable:** I can enter an optional due amount left from before; the bill shows that due separately and includes it in the total payable.
- [x] **Create and export a bill:** I can make a bill displaying tenant name, property, date, present unit, previous unit, total units consumed, per-unit value, electricity charge, and any due amount; I can download the bill as a PDF or image.
- [x] **Choose light or dark appearance:** I can switch between light/day mode and dark mode, and the selected appearance is retained on future visits.
- [x] **Keep the interface responsive:** The React interface remains usable on desktop and mobile screen sizes.
- [x] **Keep the MySQL connection local/server-side:** The managed project MySQL database stays enabled; local development can read `DATABASE_URL` from a Git-ignored `.env`, with a safe `.env.example` template.
- [x] **Leave deployment packaging to the owner:** Deployment-specific files and the hosted container deployment declaration are intentionally omitted at the user's latest request; application source and runtime dependencies are retained.
