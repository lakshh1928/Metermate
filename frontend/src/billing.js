export function calculateBill({ previous, current, rate, due = 0, extra = 0 }) {
  const values = [previous, current, rate, due, extra].map(Number);
  if (values.some((value) => !Number.isFinite(value) || value < 0)) {
    throw new Error("Enter zero or a positive number in each amount field.");
  }
  const [previousReading, presentReading, unitRate, previousDue, extraCharge] = values;
  if (presentReading < previousReading) {
    throw new Error("The present meter reading cannot be lower than the previous reading.");
  }
  const units = presentReading - previousReading;
  const energyCharge = Math.round((units * unitRate + Number.EPSILON) * 100) / 100;
  const total = Math.round((energyCharge + previousDue + extraCharge + Number.EPSILON) * 100) / 100;
  return { units, energyCharge, previousDue, extraCharge, total, rate: unitRate };
}

export function isValidBackup(value) {
  if (!isRecord(value) || value.version !== 1 || !Array.isArray(value.properties) || !Array.isArray(value.tenants) || !Array.isArray(value.bills) || !isAmount(value.rate)) return false;
  if (!value.properties.every((property) => hasIdAndName(property))) return false;
  const propertyIds = new Set(value.properties.map((property) => property.id));
  if (propertyIds.size !== value.properties.length) return false;
  const validTenants = value.tenants.every((tenant) => hasIdAndName(tenant) && propertyIds.has(tenant.propertyId) && isAmount(tenant.startReading) && isAmount(tenant.lastReading) && isAmount(tenant.outstandingDue));
  if (!validTenants || new Set(value.tenants.map((tenant) => tenant.id)).size !== value.tenants.length) return false;
  return value.bills.every((bill) => {
    if (!isRecord(bill) || typeof bill.id !== "string" || !bill.id || typeof bill.tenantId !== "string" || !bill.tenantId || typeof bill.tenantName !== "string" || !bill.tenantName.trim() || typeof bill.propertyId !== "string" || !bill.propertyId || typeof bill.propertyName !== "string" || !bill.propertyName.trim() || !isBillDate(bill.date) || !["Outstanding", "Partially paid", "Paid", "Carried forward"].includes(bill.status)) return false;
    const extraCharge = bill.extraCharge ?? 0;
    const amounts = [bill.previous, bill.present, bill.rate, bill.units, bill.energyCharge, bill.previousDue, extraCharge, bill.total];
    if (!amounts.every(isAmount) || bill.present < bill.previous) return false;
    const expected = calculateBill({ previous: bill.previous, current: bill.present, rate: bill.rate, due: bill.previousDue, extra: extraCharge });
    return Math.abs(bill.units - expected.units) < 1e-8 && bill.energyCharge === expected.energyCharge && bill.total === expected.total;
  });
}

const isRecord = (value) => value !== null && typeof value === "object" && !Array.isArray(value);
const hasIdAndName = (value) => isRecord(value) && typeof value.id === "string" && value.id.length > 0 && typeof value.name === "string" && value.name.trim().length > 0;
const isAmount = (value) => typeof value === "number" && Number.isFinite(value) && value >= 0;
const isBillDate = (value) => typeof value === "string" && /^\d{4}-\d{2}-\d{2}$/.test(value) && !Number.isNaN(new Date(`${value}T00:00:00`).getTime());
