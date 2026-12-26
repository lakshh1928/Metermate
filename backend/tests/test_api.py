import os
from pathlib import Path
import sys

os.environ["DATABASE_URL"] = "sqlite:///:memory:"
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from fastapi.testclient import TestClient  # noqa: E402
from app.database import Base, engine  # noqa: E402
from app.main import app  # noqa: E402


client = TestClient(app)


def setup_function():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    client.headers.clear()
    res = client.post("/api/auth/register", json={"name": "Owner One", "email": "owner1@example.com", "password": "password123"})
    assert res.status_code == 201
    client.headers["Authorization"] = f"Bearer {res.json()['token']}"


def auth_headers(name: str, email: str, password: str = "password123") -> dict:
    res = client.post("/api/auth/register", json={"name": name, "email": email, "password": password})
    assert res.status_code == 201
    return {"Authorization": f"Bearer {res.json()['token']}"}


def create_property_and_tenant():
    property_response = client.post("/api/properties", json={"name": "Maple Residency", "address": "Sector 5", "meterLabel": "Main"})
    assert property_response.status_code == 201
    property_record = property_response.json()
    tenant_response = client.post("/api/tenants", json={"name": "Asha Rao", "propertyId": property_record["id"], "unit": "2B", "startReading": 230})
    assert tenant_response.status_code == 201
    return property_record, tenant_response.json()


def test_health_and_default_rate():
    assert client.get("/api/health").json() == {"status": "ok", "database": "connected"}
    assert client.get("/api/bootstrap").json()["rate"] == 13.0


def test_requires_auth_and_isolates_user_workspaces():
    anon = TestClient(app)
    assert anon.get("/api/bootstrap").status_code == 401

    prop, _ = create_property_and_tenant()
    other_headers = auth_headers("Owner Two", "owner2@example.com")
    assert client.get("/api/bootstrap", headers=other_headers).json()["properties"] == []
    assert client.patch(f"/api/properties/{prop['id']}", headers=other_headers, json={"name": "Stolen"}).status_code == 404


def test_billing_rounding_due_carry_forward_and_settlement():
    _, tenant = create_property_and_tenant()
    response = client.post("/api/bills", json={"tenantId": tenant["id"], "date": "2026-12-05", "previous": 230, "present": 310, "due": 125})
    assert response.status_code == 201
    first = response.json()
    assert first["units"] == 80.0
    assert first["rate"] == 13.0
    assert first["energyCharge"] == 1040.0
    assert first["previousDue"] == 125.0
    assert first["total"] == 1165.0

    second_response = client.post("/api/bills", json={"tenantId": tenant["id"], "date": "2026-12-06", "previous": 310, "present": 311.25, "due": 1165, "extraCharge": 50, "extraChargeNote": "Late fee"})
    second = second_response.json()
    assert second_response.status_code == 201
    assert second["units"] == 1.25
    assert second["energyCharge"] == 16.25
    assert second["extraCharge"] == 50.0
    assert second["extraChargeNote"] == "Late fee"
    assert second["total"] == 1231.25
    snapshot = client.get("/api/bootstrap").json()
    assert snapshot["tenants"][0]["lastReading"] == 311.25
    assert snapshot["tenants"][0]["outstandingDue"] == 1231.25
    assert next(item for item in snapshot["bills"] if item["id"] == first["id"])["status"] == "Carried forward"

    settled = client.post(f"/api/bills/{second['id']}/settle")
    assert settled.status_code == 200
    assert settled.json()["status"] == "Paid"
    assert settled.json()["paidAmount"] == 1231.25
    assert client.get("/api/bootstrap").json()["tenants"][0]["outstandingDue"] == 0


def test_partial_settlement_leaves_remainder_in_outstanding_due():
    _, tenant = create_property_and_tenant()
    bill = client.post("/api/bills", json={"tenantId": tenant["id"], "date": "2026-12-05", "previous": 230, "present": 330, "due": 0}).json()
    assert bill["total"] == 1300.0

    half = client.post(f"/api/bills/{bill['id']}/settle", json={"mode": "partial", "paidAmount": 500})
    assert half.status_code == 200
    assert half.json()["status"] == "Partially paid"
    assert half.json()["paidAmount"] == 500.0
    assert half.json()["remainingDue"] == 800.0
    assert client.get("/api/bootstrap").json()["tenants"][0]["outstandingDue"] == 800.0

    rest = client.post(f"/api/bills/{bill['id']}/settle", json={"mode": "full"})
    assert rest.status_code == 200
    assert rest.json()["status"] == "Paid"
    assert rest.json()["paidAmount"] == 1300.0
    assert client.get("/api/bootstrap").json()["tenants"][0]["outstandingDue"] == 0.0


def test_rejects_lower_meter_reading_and_negative_values():
    _, tenant = create_property_and_tenant()
    lower = client.post("/api/bills", json={"tenantId": tenant["id"], "date": "2026-12-05", "previous": 230, "present": 229, "due": 0})
    assert lower.status_code == 422
    negative = client.patch("/api/settings", json={"rate": -1})
    assert negative.status_code == 422


def test_property_with_tenant_cannot_be_removed_and_bill_history_survives_deletion():
    property_record, tenant = create_property_and_tenant()
    blocked = client.delete(f"/api/properties/{property_record['id']}")
    assert blocked.status_code == 409
    bill = client.post("/api/bills", json={"tenantId": tenant["id"], "date": "2026-12-05", "previous": 230, "present": 240, "due": 0}).json()
    assert client.delete(f"/api/tenants/{tenant['id']}").status_code == 204
    assert client.delete(f"/api/properties/{property_record['id']}").status_code == 204
    history = client.get("/api/bootstrap").json()["bills"]
    assert history[0]["id"] == bill["id"]
    assert history[0]["tenantName"] == "Asha Rao"
    assert history[0]["propertyName"] == "Maple Residency"
    assert history[0]["status"] == "Carried forward"


def test_backup_round_trip_and_replacement_requires_explicit_confirmation():
    create_property_and_tenant()
    backup = client.get("/api/backup").json()
    unconfirmed = client.post("/api/backup/import", json={"backup": backup, "strategy": "replace"})
    assert unconfirmed.status_code == 400
    restored = client.post("/api/backup/import", json={"backup": backup, "strategy": "replace", "confirmReplace": True})
    assert restored.status_code == 200
    assert restored.json()["propertiesImported"] == 1
    assert restored.json()["tenantsImported"] == 1
    assert client.get("/api/bootstrap").json()["rate"] == 13.0


def test_bootstrap_shaped_browser_backup_with_property_name_is_accepted():
    create_property_and_tenant()
    snapshot = client.get("/api/bootstrap").json()
    browser_backup = {"version": 1, "exportedAt": "2026-12-05T00:00:00Z", "properties": snapshot["properties"], "tenants": snapshot["tenants"], "bills": snapshot["bills"], "rate": snapshot["rate"]}
    assert browser_backup["tenants"][0]["propertyName"] == "Maple Residency"

    response = client.post("/api/backup/import", json={"backup": browser_backup, "strategy": "merge"})
    assert response.status_code == 200
    assert response.json()["duplicatesSkipped"] == 2


def test_invalid_backup_arithmetic_is_rejected():
    bad_backup = {
        "version": 1, "rate": 13,
        "properties": [{"id": "p1", "name": "Flat"}],
        "tenants": [{"id": "t1", "name": "Tenant", "propertyId": "p1", "startReading": 0, "lastReading": 80, "outstandingDue": 0}],
        "bills": [{"id": "b1", "tenantId": "t1", "tenantName": "Tenant", "propertyId": "p1", "propertyName": "Flat", "date": "2026-12-05", "previous": 0, "present": 80, "rate": 13, "units": 80, "energyCharge": 1040, "previousDue": 20, "total": 1000, "status": "Outstanding"}],
    }
    response = client.post("/api/backup/import", json={"backup": bad_backup, "strategy": "merge"})
    assert response.status_code == 422
    assert client.get("/api/bootstrap").json()["properties"] == []


def test_edit_and_delete_outstanding_bill_restores_tenant_balance():
    _, tenant = create_property_and_tenant()
    first = client.post("/api/bills", json={"tenantId": tenant["id"], "date": "2026-12-05", "previous": 230, "present": 250, "due": 0}).json()
    second = client.post("/api/bills", json={"tenantId": tenant["id"], "date": "2026-12-06", "previous": 250, "present": 300, "due": 260, "extraCharge": 20}).json()

    edited = client.patch(f"/api/bills/{second['id']}", json={"date": "2026-12-06", "previous": 250, "present": 280, "due": 260, "extraCharge": 40, "extraChargeNote": "Late fee"})
    assert edited.status_code == 200
    assert edited.json()["units"] == 30.0
    assert edited.json()["total"] == 690.0
    snapshot = client.get("/api/bootstrap").json()
    assert snapshot["tenants"][0]["lastReading"] == 280.0
    assert snapshot["tenants"][0]["outstandingDue"] == 690.0

    deleted = client.delete(f"/api/bills/{second['id']}")
    assert deleted.status_code == 204
    restored = client.get("/api/bootstrap").json()
    assert restored["tenants"][0]["lastReading"] == 250.0
    assert restored["tenants"][0]["outstandingDue"] == 260.0
    assert restored["bills"][0]["id"] == first["id"]
    assert restored["bills"][0]["status"] == "Outstanding"
