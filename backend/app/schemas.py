from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal, ROUND_HALF_UP
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


Amount = Annotated[Decimal, Field(ge=Decimal("0"), max_digits=14, decimal_places=2)]
Money = Annotated[Decimal, Field(ge=Decimal("0"), max_digits=14, decimal_places=2)]


def cents(value: Decimal) -> Decimal:
    return value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


class InputModel(BaseModel):
    model_config = ConfigDict(extra="forbid", populate_by_name=True, str_strip_whitespace=True)


class RegisterInput(InputModel):
    name: str = Field(min_length=1, max_length=70)
    email: str = Field(min_length=3, max_length=120)
    password: str = Field(min_length=6, max_length=128)

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: str) -> str:
        cleaned = value.strip().lower()
        if "@" not in cleaned or "." not in cleaned.split("@", 1)[1]:
            raise ValueError("Enter a valid email address.")
        return cleaned


class LoginInput(InputModel):
    email: str = Field(min_length=3, max_length=120)
    password: str = Field(min_length=1, max_length=128)

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: str) -> str:
        return value.strip().lower()


class PropertyInput(InputModel):
    name: str = Field(min_length=1, max_length=70)
    address: str = Field(default="", max_length=130)
    meter_label: str = Field(default="", alias="meterLabel", max_length=45)


class TenantInput(InputModel):
    name: str = Field(min_length=1, max_length=70)
    property_id: str = Field(alias="propertyId", min_length=1, max_length=80)
    unit: str = Field(default="", max_length=40)
    phone: str = Field(default="", max_length=30)
    start_reading: Amount = Field(alias="startReading")


class RateInput(InputModel):
    rate: Amount


class BillInput(InputModel):
    tenant_id: str = Field(alias="tenantId", min_length=1, max_length=80)
    date: date
    previous: Amount
    present: Amount
    due: Amount = Decimal("0")
    extra_charge: Amount = Field(default=Decimal("0"), alias="extraCharge")
    extra_charge_note: str = Field(default="", alias="extraChargeNote", max_length=120)


class BillUpdateInput(InputModel):
    date: date
    previous: Amount
    present: Amount
    due: Amount = Decimal("0")
    extra_charge: Amount = Field(default=Decimal("0"), alias="extraCharge")
    extra_charge_note: str = Field(default="", alias="extraChargeNote", max_length=120)


class BillSettleInput(InputModel):
    mode: Literal["full", "partial"] = "full"
    paid_amount: Amount | None = Field(default=None, alias="paidAmount")


class BackupProperty(InputModel):
    id: str = Field(min_length=1, max_length=80)
    name: str = Field(min_length=1, max_length=70)
    address: str = Field(default="", max_length=130)
    meter_label: str = Field(default="", alias="meterLabel", max_length=45)
    created_at: datetime | None = Field(default=None, alias="createdAt")


class BackupTenant(InputModel):
    id: str = Field(min_length=1, max_length=80)
    name: str = Field(min_length=1, max_length=70)
    property_id: str = Field(alias="propertyId", min_length=1, max_length=80)
    property_name: str | None = Field(default=None, alias="propertyName", max_length=70)
    unit: str = Field(default="", max_length=40)
    phone: str = Field(default="", max_length=30)
    start_reading: Amount = Field(alias="startReading")
    last_reading: Amount = Field(alias="lastReading")
    outstanding_due: Amount = Field(alias="outstandingDue")
    created_at: datetime | None = Field(default=None, alias="createdAt")


class BackupBill(InputModel):
    id: str = Field(min_length=1, max_length=80)
    tenant_id: str = Field(alias="tenantId", min_length=1, max_length=80)
    tenant_name: str = Field(alias="tenantName", min_length=1, max_length=70)
    property_id: str = Field(alias="propertyId", min_length=1, max_length=80)
    property_name: str = Field(alias="propertyName", min_length=1, max_length=70)
    unit: str = Field(default="", max_length=40)
    date: date
    previous: Amount
    present: Amount
    rate: Amount
    units: Amount
    energy_charge: Money = Field(alias="energyCharge")
    previous_due: Amount = Field(alias="previousDue")
    extra_charge: Amount = Field(default=Decimal("0"), alias="extraCharge")
    extra_charge_note: str = Field(default="", alias="extraChargeNote", max_length=120)
    total: Money
    paid_amount: Amount = Field(default=Decimal("0"), alias="paidAmount")
    status: Literal["Outstanding", "Partially paid", "Paid", "Carried forward"]
    created_at: datetime | None = Field(default=None, alias="createdAt")

    @model_validator(mode="after")
    def check_calculation(self):
        if self.present < self.previous:
            raise ValueError("A bill's present reading cannot be lower than its previous reading.")
        expected_units = self.present - self.previous
        expected_charge = cents(expected_units * self.rate)
        expected_total = cents(expected_charge + self.previous_due + self.extra_charge)
        if self.units != expected_units or self.energy_charge != expected_charge or self.total != expected_total:
            raise ValueError("A backup bill's units, electricity charge, or total does not match its readings and dues.")
        return self


class BackupInput(InputModel):
    version: Literal[1]
    rate: Amount
    properties: list[BackupProperty]
    tenants: list[BackupTenant]
    bills: list[BackupBill]
    exported_at: datetime | None = Field(default=None, alias="exportedAt")

    @model_validator(mode="after")
    def check_references_and_unique_ids(self):
        property_ids = [item.id for item in self.properties]
        tenant_ids = [item.id for item in self.tenants]
        bill_ids = [item.id for item in self.bills]
        if len(set(property_ids)) != len(property_ids):
            raise ValueError("The backup contains duplicate property IDs.")
        if len(set(tenant_ids)) != len(tenant_ids):
            raise ValueError("The backup contains duplicate tenant IDs.")
        if len(set(bill_ids)) != len(bill_ids):
            raise ValueError("The backup contains duplicate bill IDs.")
        property_id_set = set(property_ids)
        if any(item.property_id not in property_id_set for item in self.tenants):
            raise ValueError("Every backup tenant must reference a property in the backup.")
        return self


class BackupImportInput(InputModel):
    backup: BackupInput
    strategy: Literal["merge", "replace"] = "merge"
    confirm_replace: bool = Field(default=False, alias="confirmReplace")
