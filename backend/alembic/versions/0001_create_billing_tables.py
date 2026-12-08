"""Create MeterMate billing tables.

Revision ID: 0001_create_billing_tables
Revises:
Create Date: 2026-12-05
"""
from alembic import op
import sqlalchemy as sa

revision = "0001_create_billing_tables"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "properties",
        sa.Column("id", sa.String(length=80), nullable=False),
        sa.Column("name", sa.String(length=70), nullable=False),
        sa.Column("address", sa.String(length=130), server_default="", nullable=False),
        sa.Column("meter_label", sa.String(length=45), server_default="", nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_table(
        "tenants",
        sa.Column("id", sa.String(length=80), nullable=False),
        sa.Column("name", sa.String(length=70), nullable=False),
        sa.Column("property_id", sa.String(length=80), nullable=False),
        sa.Column("unit", sa.String(length=40), server_default="", nullable=False),
        sa.Column("phone", sa.String(length=30), server_default="", nullable=False),
        sa.Column("start_reading", sa.Numeric(precision=14, scale=2), nullable=False),
        sa.Column("last_reading", sa.Numeric(precision=14, scale=2), nullable=False),
        sa.Column("outstanding_due", sa.Numeric(precision=14, scale=2), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(["property_id"], ["properties.id"], ondelete="RESTRICT"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_tenants_property_id", "tenants", ["property_id"], unique=False)
    op.create_table(
        "workspace_settings",
        sa.Column("id", sa.String(length=24), nullable=False),
        sa.Column("rate", sa.Numeric(precision=14, scale=2), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_table(
        "bills",
        sa.Column("id", sa.String(length=80), nullable=False),
        sa.Column("tenant_id", sa.String(length=80), nullable=True),
        sa.Column("tenant_id_snapshot", sa.String(length=80), nullable=False),
        sa.Column("tenant_name", sa.String(length=70), nullable=False),
        sa.Column("property_id", sa.String(length=80), nullable=True),
        sa.Column("property_id_snapshot", sa.String(length=80), nullable=False),
        sa.Column("property_name", sa.String(length=70), nullable=False),
        sa.Column("unit", sa.String(length=40), server_default="", nullable=False),
        sa.Column("bill_date", sa.Date(), nullable=False),
        sa.Column("previous", sa.Numeric(precision=14, scale=2), nullable=False),
        sa.Column("present", sa.Numeric(precision=14, scale=2), nullable=False),
        sa.Column("rate", sa.Numeric(precision=14, scale=2), nullable=False),
        sa.Column("units", sa.Numeric(precision=14, scale=2), nullable=False),
        sa.Column("energy_charge", sa.Numeric(precision=14, scale=2), nullable=False),
        sa.Column("previous_due", sa.Numeric(precision=14, scale=2), nullable=False),
        sa.Column("total", sa.Numeric(precision=14, scale=2), nullable=False),
        sa.Column("status", sa.String(length=24), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(["property_id"], ["properties.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["tenant_id"], ["tenants.id"], ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_bills_created_at", "bills", ["created_at"], unique=False)
    op.create_index("ix_bills_tenant_status", "bills", ["tenant_id", "status"], unique=False)
    op.execute(sa.text("INSERT INTO workspace_settings (id, rate, updated_at) VALUES ('default', 13.00, CURRENT_TIMESTAMP)"))


def downgrade() -> None:
    op.drop_index("ix_bills_tenant_status", table_name="bills")
    op.drop_index("ix_bills_created_at", table_name="bills")
    op.drop_table("bills")
    op.drop_table("workspace_settings")
    op.drop_index("ix_tenants_property_id", table_name="tenants")
    op.drop_table("tenants")
    op.drop_table("properties")
