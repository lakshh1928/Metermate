from __future__ import annotations

from datetime import datetime, timezone
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
import os
import uuid

from fastapi import Depends, FastAPI, HTTPException, Response, status
from fastapi.staticfiles import StaticFiles
from sqlalchemy import delete, func, select, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from .database import engine, get_db
from .models import Bill, Property, Tenant, WorkspaceSetting, utc_now_naive
from .schemas import BackupImportInput, BillInput, BillUpdateInput, PropertyInput, RateInput, TenantInput


app = FastAPI(title="MeterMate API", version="2.0.0")
CENT = Decimal("0.01")


def q2(value: Decimal) -> Decimal:
    return Decimal(value).quantize(CENT, rounding=ROUND_HALF_UP)


def to_float(value) -> float:
    return float(value or 0)


def iso_datetime(value: datetime | None) -> str:
    return (value or utc_now_naive()).replace(tzinfo=timezone.utc).isoformat()


def get_or_create_settings(db: Session) -> WorkspaceSetting:
    setting = db.get(WorkspaceSetting, "default")
    if setting is not None:
        return setting
    setting = WorkspaceSetting(id="default", rate=Decimal("13.00"))
    db.add(setting)
    try:
        db.commit()
        db.refresh(setting)
        return setting
    except IntegrityError:
        db.rollback()
        setting = db.get(WorkspaceSetting, "default")
        if setting is None:
            raise
        return setting


def property_json(item: Property) -> dict:
    return {
        "id": item.id, "name": item.name, "address": item.address,
        "meterLabel": item.meter_label, "createdAt": iso_datetime(item.created_at),
    }


def tenant_json(item: Tenant, property_name: str | None = None) -> dict:
    result = {
        "id": item.id, "name": item.name, "propertyId": item.property_id,
        "unit": item.unit, "phone": item.phone,
        "startReading": to_float(item.start_reading), "lastReading": to_float(item.last_reading),
        "outstandingDue": to_float(item.outstanding_due), "createdAt": iso_datetime(item.created_at),
    }
    if property_name is not None:
        result["propertyName"] = property_name
    return result


def bill_json(item: Bill) -> dict:
    return {
        "id": item.id, "tenantId": item.tenant_id_snapshot, "tenantName": item.tenant_name,
        "propertyId": item.property_id_snapshot, "propertyName": item.property_name,
        "unit": item.unit, "date": item.bill_date.isoformat(),
        "previous": to_float(item.previous), "present": to_float(item.present),
        "rate": to_float(item.rate), "units": to_float(item.units),
        "energyCharge": to_float(item.energy_charge), "previousDue": to_float(item.previous_due),
        "extraCharge": to_float(item.extra_charge), "extraChargeNote": item.extra_charge_note,
        "total": to_float(item.total), "status": item.status, "createdAt": iso_datetime(item.created_at),
    }


def backup_json(db: Session) -> dict:
    setting = get_or_create_settings(db)
    properties = db.scalars(select(Property).order_by(Property.created_at, Property.id)).all()
    tenants = db.scalars(select(Tenant).order_by(Tenant.created_at, Tenant.id)).all()
    bills = db.scalars(select(Bill).order_by(Bill.created_at.desc(), Bill.id.desc())).all()
    return {
        "version": 1, "exportedAt": datetime.now(timezone.utc).isoformat(),
        "properties": [property_json(item) for item in properties],
        "tenants": [tenant_json(item) for item in tenants],
        "bills": [bill_json(item) for item in bills], "rate": to_float(setting.rate),
    }


@app.get("/api/health")
def health():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        return {"status": "ok", "database": "connected"}
    except Exception as exc:
        raise HTTPException(status_code=503, detail="Database connection is not ready.") from exc


@app.get("/api/bootstrap")
def bootstrap(db: Session = Depends(get_db)):
    setting = get_or_create_settings(db)
    properties = db.scalars(select(Property).order_by(Property.created_at, Property.id)).all()
    tenants = db.scalars(select(Tenant).order_by(Tenant.created_at.desc(), Tenant.id)).all()
    bills = db.scalars(select(Bill).order_by(Bill.created_at.desc(), Bill.id.desc())).all()
    property_names = {item.id: item.name for item in properties}
    return {
        "properties": [property_json(item) for item in properties],
        "tenants": [tenant_json(item, property_names.get(item.property_id)) for item in tenants],
        "bills": [bill_json(item) for item in bills], "rate": to_float(setting.rate),
    }


@app.post("/api/properties", status_code=status.HTTP_201_CREATED)
def create_property(payload: PropertyInput, db: Session = Depends(get_db)):
    item = Property(id=f"mm-{uuid.uuid4()}", name=payload.name, address=payload.address, meter_label=payload.meter_label)
    db.add(item)
    db.commit()
    db.refresh(item)
    return property_json(item)


@app.patch("/api/properties/{property_id}")
def update_property(property_id: str, payload: PropertyInput, db: Session = Depends(get_db)):
    item = db.get(Property, property_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Property not found.")
    item.name, item.address, item.meter_label = payload.name, payload.address, payload.meter_label
    db.commit()
    db.refresh(item)
    return property_json(item)


@app.delete("/api/properties/{property_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_property(property_id: str, db: Session = Depends(get_db)):
    item = db.get(Property, property_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Property not found.")
    tenant_count = db.scalar(select(func.count()).select_from(Tenant).where(Tenant.property_id == property_id)) or 0
    if tenant_count:
        raise HTTPException(status_code=409, detail=f"Move or delete its {tenant_count} tenant(s) before removing this property.")
    db.delete(item)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@app.post("/api/tenants", status_code=status.HTTP_201_CREATED)
def create_tenant(payload: TenantInput, db: Session = Depends(get_db)):
    if db.get(Property, payload.property_id) is None:
        raise HTTPException(status_code=404, detail="Select an existing property for this tenant.")
    item = Tenant(
        id=f"mm-{uuid.uuid4()}", name=payload.name, property_id=payload.property_id,
        unit=payload.unit, phone=payload.phone, start_reading=payload.start_reading,
        last_reading=payload.start_reading, outstanding_due=Decimal("0.00"),
    )
    db.add(item)
    db.commit()
    db.refresh(item)
    property_item = db.get(Property, item.property_id)
    return tenant_json(item, property_item.name if property_item else None)


@app.patch("/api/tenants/{tenant_id}")
def update_tenant(tenant_id: str, payload: TenantInput, db: Session = Depends(get_db)):
    item = db.get(Tenant, tenant_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Tenant not found.")
    if db.get(Property, payload.property_id) is None:
        raise HTTPException(status_code=404, detail="Select an existing property for this tenant.")
    item.name, item.property_id = payload.name, payload.property_id
    item.unit, item.phone = payload.unit, payload.phone
    item.start_reading = payload.start_reading
    item.last_reading = payload.start_reading
    db.commit()
    db.refresh(item)
    property_item = db.get(Property, item.property_id)
    return tenant_json(item, property_item.name if property_item else None)


@app.delete("/api/tenants/{tenant_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_tenant(tenant_id: str, db: Session = Depends(get_db)):
    item = db.get(Tenant, tenant_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Tenant not found.")
    outstanding = db.scalars(select(Bill).where(Bill.tenant_id == tenant_id, Bill.status == "Outstanding")).all()
    for bill in outstanding:
        bill.status = "Carried forward"
    db.delete(item)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@app.patch("/api/settings")
def update_settings(payload: RateInput, db: Session = Depends(get_db)):
    setting = get_or_create_settings(db)
    setting.rate = q2(payload.rate)
    setting.updated_at = utc_now_naive()
    db.commit()
    db.refresh(setting)
    return {"rate": to_float(setting.rate)}


@app.post("/api/bills", status_code=status.HTTP_201_CREATED)
def create_bill(payload: BillInput, db: Session = Depends(get_db)):
    tenant = db.get(Tenant, payload.tenant_id)
    if tenant is None:
        raise HTTPException(status_code=404, detail="Tenant not found.")
    if payload.present < payload.previous:
        raise HTTPException(status_code=422, detail="The present meter reading cannot be lower than the previous reading.")
    property_item = db.get(Property, tenant.property_id)
    if property_item is None:
        raise HTTPException(status_code=409, detail="The tenant's property no longer exists.")
    setting = get_or_create_settings(db)
    units = q2(payload.present - payload.previous)
    energy_charge = q2(units * Decimal(setting.rate))
    previous_due = q2(payload.due)
    extra_charge = q2(payload.extra_charge)
    total = q2(energy_charge + previous_due + extra_charge)
    previous_bills = db.scalars(select(Bill).where(Bill.tenant_id == tenant.id, Bill.status == "Outstanding")).all()
    for earlier in previous_bills:
        earlier.status = "Carried forward"
    bill = Bill(
        id=f"mm-{uuid.uuid4()}", tenant_id=tenant.id, tenant_id_snapshot=tenant.id,
        tenant_name=tenant.name, property_id=property_item.id, property_id_snapshot=property_item.id,
        property_name=property_item.name, unit=tenant.unit, bill_date=payload.date,
        previous=q2(payload.previous), present=q2(payload.present), rate=q2(Decimal(setting.rate)),
        units=units, energy_charge=energy_charge, previous_due=previous_due,
        extra_charge=extra_charge, extra_charge_note=payload.extra_charge_note, total=total,
        status="Outstanding", created_at=utc_now_naive(),
    )
    tenant.last_reading = q2(payload.present)
    tenant.outstanding_due = total
    db.add(bill)
    db.commit()
    db.refresh(bill)
    return bill_json(bill)


@app.post("/api/bills/{bill_id}/settle")
def settle_bill(bill_id: str, db: Session = Depends(get_db)):
    bill = db.get(Bill, bill_id)
    if bill is None:
        raise HTTPException(status_code=404, detail="Bill not found.")
    if bill.status != "Outstanding":
        raise HTTPException(status_code=409, detail="Only an outstanding bill can be settled.")
    bill.status = "Paid"
    tenant = db.get(Tenant, bill.tenant_id) if bill.tenant_id else None
    if tenant is not None:
        tenant.outstanding_due = Decimal("0.00")
    db.commit()
    db.refresh(bill)
    return bill_json(bill)


@app.patch("/api/bills/{bill_id}")
def update_bill(bill_id: str, payload: BillUpdateInput, db: Session = Depends(get_db)):
    bill = db.get(Bill, bill_id)
    if bill is None:
        raise HTTPException(status_code=404, detail="Bill not found.")
    if bill.status != "Outstanding":
        raise HTTPException(status_code=409, detail="Only an outstanding bill can be edited.")
    if payload.present < payload.previous:
        raise HTTPException(status_code=422, detail="The present meter reading cannot be lower than the previous reading.")

    units = q2(payload.present - payload.previous)
    energy_charge = q2(units * Decimal(bill.rate))
    previous_due = q2(payload.due)
    extra_charge = q2(payload.extra_charge)
    total = q2(energy_charge + previous_due + extra_charge)

    bill.bill_date = payload.date
    bill.previous = q2(payload.previous)
    bill.present = q2(payload.present)
    bill.units = units
    bill.energy_charge = energy_charge
    bill.previous_due = previous_due
    bill.extra_charge = extra_charge
    bill.extra_charge_note = payload.extra_charge_note
    bill.total = total

    tenant = db.get(Tenant, bill.tenant_id) if bill.tenant_id else None
    if tenant is not None:
        tenant.last_reading = q2(payload.present)
        tenant.outstanding_due = total
    db.commit()
    db.refresh(bill)
    return bill_json(bill)


@app.delete("/api/bills/{bill_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_bill(bill_id: str, db: Session = Depends(get_db)):
    bill = db.get(Bill, bill_id)
    if bill is None:
        raise HTTPException(status_code=404, detail="Bill not found.")
    tenant = db.get(Tenant, bill.tenant_id) if bill.tenant_id else None
    was_outstanding = bill.status == "Outstanding"
    db.delete(bill)
    db.flush()

    if tenant is not None:
        latest = db.scalars(
            select(Bill).where(Bill.tenant_id == tenant.id).order_by(Bill.created_at.desc(), Bill.id.desc())
        ).first()
        tenant.last_reading = latest.present if latest is not None else tenant.start_reading
        if was_outstanding:
            if latest is not None and latest.status == "Carried forward":
                latest.status = "Outstanding"
                tenant.outstanding_due = latest.total
            elif latest is not None and latest.status == "Outstanding":
                tenant.outstanding_due = latest.total
            else:
                tenant.outstanding_due = Decimal("0.00")
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@app.get("/api/backup")
def export_backup(db: Session = Depends(get_db)):
    return backup_json(db)


@app.post("/api/backup/import")
def import_backup(payload: BackupImportInput, db: Session = Depends(get_db)):
    if payload.strategy == "replace" and not payload.confirm_replace:
        raise HTTPException(status_code=400, detail="Confirm full database replacement before restoring this backup.")

    backup = payload.backup
    setting = get_or_create_settings(db)
    before_count = sum((db.scalar(select(func.count()).select_from(model)) or 0) for model in (Property, Tenant, Bill))
    imported = {"propertiesImported": 0, "tenantsImported": 0, "billsImported": 0, "duplicatesSkipped": 0}

    if payload.strategy == "replace":
        db.execute(delete(Bill))
        db.execute(delete(Tenant))
        db.execute(delete(Property))
        db.flush()

    existing_property_ids = set(db.scalars(select(Property.id)).all())
    for record in backup.properties:
        if payload.strategy == "merge" and record.id in existing_property_ids:
            imported["duplicatesSkipped"] += 1
            continue
        db.add(Property(id=record.id, name=record.name, address=record.address, meter_label=record.meter_label,
                        created_at=record.created_at.replace(tzinfo=None) if record.created_at else utc_now_naive()))
        imported["propertiesImported"] += 1
    db.flush()

    existing_tenant_ids = set(db.scalars(select(Tenant.id)).all())
    for record in backup.tenants:
        if payload.strategy == "merge" and record.id in existing_tenant_ids:
            imported["duplicatesSkipped"] += 1
            continue
        db.add(Tenant(id=record.id, name=record.name, property_id=record.property_id, unit=record.unit,
                      phone=record.phone, start_reading=record.start_reading, last_reading=record.last_reading,
                      outstanding_due=record.outstanding_due,
                      created_at=record.created_at.replace(tzinfo=None) if record.created_at else utc_now_naive()))
        imported["tenantsImported"] += 1
    db.flush()

    existing_bill_ids = set(db.scalars(select(Bill.id)).all())
    tenant_ids = set(db.scalars(select(Tenant.id)).all())
    property_ids = set(db.scalars(select(Property.id)).all())
    for record in backup.bills:
        if payload.strategy == "merge" and record.id in existing_bill_ids:
            imported["duplicatesSkipped"] += 1
            continue
        linked_tenant = record.tenant_id if record.tenant_id in tenant_ids else None
        linked_property = record.property_id if record.property_id in property_ids else None
        db.add(Bill(
            id=record.id, tenant_id=linked_tenant, tenant_id_snapshot=record.tenant_id,
            tenant_name=record.tenant_name, property_id=linked_property, property_id_snapshot=record.property_id,
            property_name=record.property_name, unit=record.unit, bill_date=record.date,
            previous=record.previous, present=record.present, rate=record.rate, units=record.units,
            energy_charge=record.energy_charge, previous_due=record.previous_due,
            extra_charge=record.extra_charge, extra_charge_note=record.extra_charge_note, total=record.total,
            status=record.status, created_at=record.created_at.replace(tzinfo=None) if record.created_at else utc_now_naive(),
        ))
        imported["billsImported"] += 1
    if payload.strategy == "replace" or before_count == 0:
        setting.rate = backup.rate
    setting.updated_at = utc_now_naive()
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=422, detail="The backup could not be imported because its record references conflict with existing data.") from exc
    return imported


static_dir = Path(os.getenv("STATIC_DIR", Path(__file__).resolve().parents[2] / "dist"))
if static_dir.is_dir():
    app.mount("/", StaticFiles(directory=static_dir, html=True), name="frontend")
