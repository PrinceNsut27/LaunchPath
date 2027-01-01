"""Phase 5 migration: mvp_definitions, enriched mvp_features, gtm_plans, and 6-stage funnel gtm_experiments.

Revision ID: 0004_phase5_mvp_gtm
Revises: 0003_phase4_market_canvas
Create Date: 2027-01-01
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision: str = "0004_phase5_mvp_gtm"
down_revision: Union[str, None] = "0003_phase4_market_canvas"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    bind = op.get_bind()
    is_postgres = bind.dialect.name == "postgresql"
    list_type = postgresql.ARRAY(sa.Text()) if is_postgres else sa.JSON()
    list_default = "{}" if is_postgres else "[]"

    evidence_status_enum = sa.Enum(
        "verified",
        "partially_validated",
        "assumption",
        "unverified",
        name="evidence_status_enum",
    )
    evidence_source_enum = sa.Enum(
        "customer_interview",
        "external_research",
        "experiment_result",
        "founder_assumption",
        "synthetic_sample",
        name="evidence_source_enum",
    )
    feature_dev_status_enum = sa.Enum(
        "backlog",
        "in_progress",
        "in_review",
        "done",
        name="feature_dev_status_enum",
    )
    if is_postgres:
        feature_dev_status_enum.create(bind, checkfirst=True)

    # New table: mvp_definitions
    op.create_table(
        "mvp_definitions",
        sa.Column("id", sa.Uuid(as_uuid=True), primary_key=True),
        sa.Column(
            "venture_id",
            sa.Uuid(as_uuid=True),
            sa.ForeignKey("ventures.id", ondelete="CASCADE"),
            unique=True,
            nullable=False,
        ),
        sa.Column("mvp_name", sa.String(length=180), nullable=False),
        sa.Column("core_hypothesis", sa.Text(), nullable=False),
        sa.Column("scope_summary", sa.Text(), nullable=False),
        sa.Column("target_launch_date", sa.Date(), nullable=True),
        sa.Column("success_criteria", sa.Text(), nullable=True),
        sa.Column("out_of_scope_notes", sa.Text(), nullable=True),
        sa.Column("evidence_status", evidence_status_enum, nullable=False, server_default="assumption"),
        sa.Column("evidence_source", evidence_source_enum, nullable=False, server_default="founder_assumption"),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )

    # Enrich mvp_features
    op.add_column("mvp_features", sa.Column("description", sa.Text(), nullable=True))
    op.add_column(
        "mvp_features",
        sa.Column("dev_status", feature_dev_status_enum, nullable=False, server_default="backlog"),
    )
    op.add_column(
        "mvp_features",
        sa.Column("dependencies", list_type, nullable=False, server_default=list_default),
    )
    op.add_column(
        "mvp_features",
        sa.Column("evidence_status", evidence_status_enum, nullable=False, server_default="assumption"),
    )

    # Enrich gtm_plans
    op.add_column("gtm_plans", sa.Column("positioning_statement", sa.Text(), nullable=True))
    op.add_column("gtm_plans", sa.Column("pricing_approach", sa.Text(), nullable=True))
    op.add_column("gtm_plans", sa.Column("marketing_strategy", sa.Text(), nullable=True))
    op.add_column("gtm_plans", sa.Column("sales_strategy", sa.Text(), nullable=True))
    op.add_column("gtm_plans", sa.Column("customer_onboarding", sa.Text(), nullable=True))
    op.add_column(
        "gtm_plans",
        sa.Column("evidence_status", evidence_status_enum, nullable=False, server_default="assumption"),
    )

    # Enrich gtm_experiments
    op.add_column("gtm_experiments", sa.Column("target_audience", sa.String(length=255), nullable=True))
    op.add_column(
        "gtm_experiments",
        sa.Column("budget_usd", sa.Numeric(12, 2), nullable=False, server_default="0.00"),
    )
    op.add_column("gtm_experiments", sa.Column("qualified_leads_count", sa.Integer(), nullable=True))
    op.add_column("gtm_experiments", sa.Column("retention_count", sa.Integer(), nullable=True))
    op.add_column("gtm_experiments", sa.Column("actual_outcome", sa.Text(), nullable=True))
    op.add_column(
        "gtm_experiments",
        sa.Column("evidence_status", evidence_status_enum, nullable=False, server_default="unverified"),
    )


def downgrade() -> None:
    for col in (
        "evidence_status",
        "actual_outcome",
        "retention_count",
        "qualified_leads_count",
        "budget_usd",
        "target_audience",
    ):
        op.drop_column("gtm_experiments", col)

    for col in (
        "evidence_status",
        "customer_onboarding",
        "sales_strategy",
        "marketing_strategy",
        "pricing_approach",
        "positioning_statement",
    ):
        op.drop_column("gtm_plans", col)

    for col in ("evidence_status", "dependencies", "dev_status", "description"):
        op.drop_column("mvp_features", col)

    op.drop_table("mvp_definitions")
