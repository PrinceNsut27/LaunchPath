"""Phase 6 & 7 migration: financial setup/status fields, founder_tasks, startup_blockers, fundraising_checklist_items.

Revision ID: 0005_phase6_7_finance_incubation
Revises: 0004_phase5_mvp_gtm
Create Date: 2027-01-01
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0005_phase6_7_finance_incubation"
down_revision: Union[str, None] = "0004_phase5_mvp_gtm"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    evidence_status_enum = sa.Enum(
        "verified",
        "partially_validated",
        "assumption",
        "unverified",
        name="evidence_status_enum",
    )

    op.add_column(
        "financial_assumptions",
        sa.Column("initial_setup_cost_usd", sa.Numeric(12, 2), nullable=False, server_default="0.00"),
    )
    op.add_column(
        "financial_assumptions",
        sa.Column("evidence_status", evidence_status_enum, nullable=False, server_default="assumption"),
    )

    op.create_table(
        "founder_tasks",
        sa.Column("id", sa.Uuid(as_uuid=True), primary_key=True),
        sa.Column("venture_id", sa.Uuid(as_uuid=True), sa.ForeignKey("ventures.id", ondelete="CASCADE"), nullable=False),
        sa.Column("milestone_id", sa.Uuid(as_uuid=True), sa.ForeignKey("milestones.id", ondelete="SET NULL"), nullable=True),
        sa.Column("title", sa.String(length=180), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("priority", sa.String(length=30), nullable=False, server_default="medium"),
        sa.Column("status", sa.String(length=30), nullable=False, server_default="todo"),
        sa.Column("due_date", sa.Date(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("idx_founder_tasks_venture", "founder_tasks", ["venture_id"])

    op.create_table(
        "startup_blockers",
        sa.Column("id", sa.Uuid(as_uuid=True), primary_key=True),
        sa.Column("venture_id", sa.Uuid(as_uuid=True), sa.ForeignKey("ventures.id", ondelete="CASCADE"), nullable=False),
        sa.Column("title", sa.String(length=180), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("severity", sa.String(length=30), nullable=False, server_default="high"),
        sa.Column("status", sa.String(length=30), nullable=False, server_default="open"),
        sa.Column("mitigation_plan", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("idx_startup_blockers_venture", "startup_blockers", ["venture_id"])

    op.create_table(
        "fundraising_checklist_items",
        sa.Column("id", sa.Uuid(as_uuid=True), primary_key=True),
        sa.Column("venture_id", sa.Uuid(as_uuid=True), sa.ForeignKey("ventures.id", ondelete="CASCADE"), nullable=False),
        sa.Column("category", sa.String(length=60), nullable=False, server_default="validation"),
        sa.Column("item_title", sa.String(length=200), nullable=False),
        sa.Column("is_completed", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("evidence_status", evidence_status_enum, nullable=False, server_default="unverified"),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("idx_fundraising_items_venture", "fundraising_checklist_items", ["venture_id"])


def downgrade() -> None:
    op.drop_index("idx_fundraising_items_venture", table_name="fundraising_checklist_items")
    op.drop_table("fundraising_checklist_items")
    op.drop_index("idx_startup_blockers_venture", table_name="startup_blockers")
    op.drop_table("startup_blockers")
    op.drop_index("idx_founder_tasks_venture", table_name="founder_tasks")
    op.drop_table("founder_tasks")
    op.drop_column("financial_assumptions", "evidence_status")
    op.drop_column("financial_assumptions", "initial_setup_cost_usd")
