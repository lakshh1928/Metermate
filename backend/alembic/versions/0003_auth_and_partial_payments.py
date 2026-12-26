"""Add users, auth sessions, owner_id scoping, and paid_amount on bills.

Revision ID: 0003_auth_and_partial_payments
Revises: 0002_add_bill_extra_charge
Create Date: 2026-12-26
"""
from alembic import op
import sqlalchemy as sa

revision = "0003_auth_and_partial_payments"
down_revision = "0002_add_bill_extra_charge"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id", sa.String(length=80), nullable=False),
        sa.Column("name", sa.String(length=70), nullable=False),
        sa.Column("email", sa.String(length=120), nullable=False),
        sa.Column("password_hash", sa.String(length=255), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_users_email", "users", ["email"], unique=True)

    op.create_table(
        "auth_sessions",
        sa.Column("token_hash", sa.String(length=64), nullable=False),
        sa.Column("user_id", sa.String(length=80), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("expires_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("token_hash"),
    )
    op.create_index("ix_auth_sessions_user_id", "auth_sessions", ["user_id"], unique=False)

    for table in ("properties", "tenants", "bills"):
        op.add_column(table, sa.Column("owner_id", sa.String(length=80), nullable=True))
        op.create_index(f"ix_{table}_owner_id", table, ["owner_id"], unique=False)
        op.create_foreign_key(f"fk_{table}_owner_id", table, "users", ["owner_id"], ["id"], ondelete="CASCADE")

    op.add_column("bills", sa.Column("paid_amount", sa.Numeric(precision=14, scale=2), server_default="0.00", nullable=False))
    op.execute(sa.text("UPDATE bills SET paid_amount = total WHERE status = 'Paid'"))

    op.alter_column("workspace_settings", "id", existing_type=sa.String(length=24), type_=sa.String(length=80), existing_nullable=False)
    op.add_column("workspace_settings", sa.Column("owner_id", sa.String(length=80), nullable=True))
    op.create_index("ix_workspace_settings_owner_id", "workspace_settings", ["owner_id"], unique=False)
    op.create_unique_constraint("uq_workspace_settings_owner_id", "workspace_settings", ["owner_id"])
    op.create_foreign_key("fk_workspace_settings_owner_id", "workspace_settings", "users", ["owner_id"], ["id"], ondelete="CASCADE")


def downgrade() -> None:
    op.drop_constraint("fk_workspace_settings_owner_id", "workspace_settings", type_="foreignkey")
    op.drop_constraint("uq_workspace_settings_owner_id", "workspace_settings", type_="unique")
    op.drop_index("ix_workspace_settings_owner_id", table_name="workspace_settings")
    op.drop_column("workspace_settings", "owner_id")
    op.alter_column("workspace_settings", "id", existing_type=sa.String(length=80), type_=sa.String(length=24), existing_nullable=False)

    op.drop_column("bills", "paid_amount")
    for table in ("bills", "tenants", "properties"):
        op.drop_constraint(f"fk_{table}_owner_id", table, type_="foreignkey")
        op.drop_index(f"ix_{table}_owner_id", table_name=table)
        op.drop_column(table, "owner_id")

    op.drop_index("ix_auth_sessions_user_id", table_name="auth_sessions")
    op.drop_table("auth_sessions")
    op.drop_index("ix_users_email", table_name="users")
    op.drop_table("users")
