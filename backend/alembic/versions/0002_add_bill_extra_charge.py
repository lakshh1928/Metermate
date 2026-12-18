"""Add extra_charge and extra_charge_note to bills.

Revision ID: 0002_add_bill_extra_charge
Revises: 0001_create_billing_tables
Create Date: 2026-12-18
"""
from alembic import op
import sqlalchemy as sa

revision = "0002_add_bill_extra_charge"
down_revision = "0001_create_billing_tables"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("bills", sa.Column("extra_charge", sa.Numeric(precision=14, scale=2), server_default="0.00", nullable=False))
    op.add_column("bills", sa.Column("extra_charge_note", sa.String(length=120), server_default="", nullable=False))


def downgrade() -> None:
    op.drop_column("bills", "extra_charge_note")
    op.drop_column("bills", "extra_charge")
