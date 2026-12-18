from datetime import date, datetime, timezone
from decimal import Decimal

from sqlalchemy import Date, DateTime, ForeignKey, Index, Numeric, String, func
from sqlalchemy.orm import Mapped, mapped_column

from .database import Base


def utc_now_naive() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


class Property(Base):
    __tablename__ = "properties"

    id: Mapped[str] = mapped_column(String(80), primary_key=True)
    name: Mapped[str] = mapped_column(String(70), nullable=False)
    address: Mapped[str] = mapped_column(String(130), nullable=False, default="")
    meter_label: Mapped[str] = mapped_column(String(45), nullable=False, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=utc_now_naive)


class Tenant(Base):
    __tablename__ = "tenants"

    id: Mapped[str] = mapped_column(String(80), primary_key=True)
    name: Mapped[str] = mapped_column(String(70), nullable=False)
    property_id: Mapped[str] = mapped_column(ForeignKey("properties.id", ondelete="RESTRICT"), nullable=False, index=True)
    unit: Mapped[str] = mapped_column(String(40), nullable=False, default="")
    phone: Mapped[str] = mapped_column(String(30), nullable=False, default="")
    start_reading: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False, default=Decimal("0.00"))
    last_reading: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False, default=Decimal("0.00"))
    outstanding_due: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False, default=Decimal("0.00"))
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=utc_now_naive)


class Bill(Base):
    __tablename__ = "bills"
    __table_args__ = (
        Index("ix_bills_created_at", "created_at"),
        Index("ix_bills_tenant_status", "tenant_id", "status"),
    )

    id: Mapped[str] = mapped_column(String(80), primary_key=True)
    tenant_id: Mapped[str | None] = mapped_column(ForeignKey("tenants.id", ondelete="SET NULL"), nullable=True)
    tenant_id_snapshot: Mapped[str] = mapped_column(String(80), nullable=False)
    tenant_name: Mapped[str] = mapped_column(String(70), nullable=False)
    property_id: Mapped[str | None] = mapped_column(ForeignKey("properties.id", ondelete="SET NULL"), nullable=True)
    property_id_snapshot: Mapped[str] = mapped_column(String(80), nullable=False)
    property_name: Mapped[str] = mapped_column(String(70), nullable=False)
    unit: Mapped[str] = mapped_column(String(40), nullable=False, default="")
    bill_date: Mapped[date] = mapped_column(Date, nullable=False)
    previous: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)
    present: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)
    rate: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)
    units: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)
    energy_charge: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)
    previous_due: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False, default=Decimal("0.00"))
    extra_charge: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False, default=Decimal("0.00"))
    extra_charge_note: Mapped[str] = mapped_column(String(120), nullable=False, default="")
    total: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)
    status: Mapped[str] = mapped_column(String(24), nullable=False, default="Outstanding")
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=utc_now_naive)


class WorkspaceSetting(Base):
    __tablename__ = "workspace_settings"

    id: Mapped[str] = mapped_column(String(24), primary_key=True, default="default")
    rate: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False, default=Decimal("13.00"))
    updated_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=utc_now_naive, onupdate=utc_now_naive)
