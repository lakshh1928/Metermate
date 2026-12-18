import test from "node:test";
import assert from "node:assert/strict";
import { calculateBill, isValidBackup } from "../frontend/src/billing.js";
import { api } from "../frontend/src/api.js";

test("calculates used units and the charge at the default ₹13 rate", () => {
  assert.deepEqual(calculateBill({ previous: 230, current: 310, rate: 13 }), {
    units: 80, energyCharge: 1040, previousDue: 0, extraCharge: 0, total: 1040, rate: 13,
  });
});

test("adds a previous due and extra add-on charge to the electricity charge", () => {
  assert.deepEqual(calculateBill({ previous: 50, current: 75, rate: 13, due: 125 }), {
    units: 25, energyCharge: 325, previousDue: 125, extraCharge: 0, total: 450, rate: 13,
  });
  assert.deepEqual(calculateBill({ previous: 50, current: 75, rate: 13, due: 125, extra: 50 }), {
    units: 25, energyCharge: 325, previousDue: 125, extraCharge: 50, total: 500, rate: 13,
  });
});

test("rounds a fractional charge to currency precision", () => {
  assert.equal(calculateBill({ previous: 0, current: 1.25, rate: 4.25 }).energyCharge, 5.31);
});

test("rejects a present reading lower than the previous reading", () => {
  assert.throws(() => calculateBill({ previous: 99, current: 30, rate: 13 }), /cannot be lower/);
});

test("rejects negative and non-numeric billing values", () => {
  assert.throws(() => calculateBill({ previous: -1, current: 30, rate: 13 }), /zero or a positive/);
  assert.throws(() => calculateBill({ previous: 1, current: 30, rate: "oops" }), /zero or a positive/);
});

test("accepts a well-formed exported backup and refuses missing collections", () => {
  assert.equal(isValidBackup({ version: 1, properties: [], tenants: [], bills: [], rate: 13 }), true);
  assert.equal(isValidBackup({ version: 1, properties: [], tenants: [], rate: 13 }), false);
  assert.equal(isValidBackup({ version: 1, properties: [], tenants: [], bills: [], rate: -1 }), false);
});

test("rejects malformed property and tenant records before restoration", () => {
  assert.equal(isValidBackup({ version: 1, properties: [null], tenants: [], bills: [], rate: 13 }), false);
  assert.equal(isValidBackup({ version: 1, properties: [{ id: "p1", name: "Flat" }], tenants: [{ id: "t1", name: "Tenant", propertyId: "missing", startReading: 0, lastReading: 0, outstandingDue: 0 }], bills: [], rate: 13 }), false);
});

test("accepts a consistent real bill and its matching property and tenant", () => {
  const backup = {
    version: 1,
    rate: 13,
    properties: [{ id: "p1", name: "Flat" }],
    tenants: [{ id: "t1", name: "Tenant", propertyId: "p1", startReading: 10, lastReading: 20, outstandingDue: 130 }],
    bills: [{ id: "b1", tenantId: "t1", tenantName: "Tenant", propertyId: "p1", propertyName: "Flat", date: "2026-12-05", previous: 10, present: 20, rate: 13, units: 10, energyCharge: 130, previousDue: 0, total: 130, status: "Outstanding" }],
  };
  assert.equal(isValidBackup(backup), true);
});

test("rejects a backup bill whose total does not match its usage and due", () => {
  const badBill = { id: "b1", tenantId: "t1", tenantName: "Tenant", propertyId: "p1", propertyName: "Flat", date: "2026-12-05", previous: 0, present: 80, rate: 13, units: 80, energyCharge: 1040, previousDue: 20, total: 1000, status: "Outstanding" };
  assert.equal(isValidBackup({ version: 1, properties: [], tenants: [], bills: [badBill], rate: 13 }), false);
});

test("treats successful 204 API responses as completed mutations", async () => {
  const originalFetch = globalThis.fetch;
  globalThis.fetch = async (path, options) => {
    assert.equal(path, "/api/tenants/t1");
    assert.equal(options.method, "DELETE");
    return new Response(null, { status: 204 });
  };
  try {
    assert.deepEqual(await api("/tenants/t1", { method: "DELETE" }), { ok: true });
  } finally {
    globalThis.fetch = originalFetch;
  }
});
