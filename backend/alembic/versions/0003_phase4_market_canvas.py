"""Phase 4 migration: industry_analyses, market_segments, and Market/Canvas evidence fields.

Revision ID: 0003_phase4_market_canvas
Revises: 0002_phase3_discovery_evidence
Create Date: 2027-01-01
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision: str = "0003_phase4_market_canvas"
down_revision: Union[str, None] = "0002_phase3_discovery_evidence"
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

    # New table: industry_analyses
    op.create_table(
        "industry_analyses",
        sa.Column("id", sa.Uuid(as_uuid=True), primary_key=True),
        sa.Column(
            "venture_id",
            sa.Uuid(as_uuid=True),
            sa.ForeignKey("ventures.id", ondelete="CASCADE"),
            unique=True,
            nullable=False,
        ),
        sa.Column("industry_name", sa.String(length=150), nullable=False),
        sa.Column("market_trends", sa.Text(), nullable=False),
        sa.Column("growth_drivers", sa.Text(), nullable=True),
        sa.Column("barriers_to_entry", sa.Text(), nullable=True),
        sa.Column("market_opportunities", list_type, nullable=False, server_default=list_default),
        sa.Column("research_sources", list_type, nullable=False, server_default=list_default),
        sa.Column("market_assumptions", sa.Text(), nullable=True),
        sa.Column("evidence_status", evidence_status_enum, nullable=False, server_default="assumption"),
        sa.Column("evidence_source", evidence_source_enum, nullable=False, server_default="external_research"),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )

    # New table: market_segments
    op.create_table(
        "market_segments",
        sa.Column("id", sa.Uuid(as_uuid=True), primary_key=True),
        sa.Column(
            "venture_id",
            sa.Uuid(as_uuid=True),
            sa.ForeignKey("ventures.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("name", sa.String(length=150), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("estimated_size", sa.String(length=120), nullable=True),
        sa.Column("urgency_score", sa.SmallInteger(), nullable=False, server_default="3"),
        sa.Column("willingness_to_pay", sa.String(length=120), nullable=True),
        sa.Column("current_alternatives", sa.Text(), nullable=True),
        sa.Column("research_sources", sa.Text(), nullable=True),
        sa.Column("market_assumptions", sa.Text(), nullable=True),
        sa.Column("evidence_status", evidence_status_enum, nullable=False, server_default="assumption"),
        sa.Column("evidence_source", evidence_source_enum, nullable=False, server_default="founder_assumption"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint("urgency_score BETWEEN 1 AND 5", name="ck_segment_urgency_range"),
    )
    op.create_index("idx_market_segments_venture", "market_segments", ["venture_id"])

    # Enrich competitors
    op.add_column("competitors", sa.Column("target_segment", sa.String(length=200), nullable=True))
    op.add_column("competitors", sa.Column("source_notes", sa.Text(), nullable=True))
    op.add_column(
        "competitors",
        sa.Column("evidence_status", evidence_status_enum, nullable=False, server_default="partially_validated"),
    )

    # Enrich market_sizings
    op.add_column(
        "market_sizings",
        sa.Column("research_sources", list_type, nullable=False, server_default=list_default),
    )
    op.add_column("market_sizings", sa.Column("market_opportunities", sa.Text(), nullable=True))
    op.add_column(
        "market_sizings",
        sa.Column("evidence_status", evidence_status_enum, nullable=False, server_default="assumption"),
    )

    # Enrich canvas_items
    op.add_column(
        "canvas_items",
        sa.Column("evidence_status", evidence_status_enum, nullable=False, server_default="assumption"),
    )
    op.add_column("canvas_items", sa.Column("source_url", sa.String(length=500), nullable=True))


def downgrade() -> None:
    op.drop_column("canvas_items", "source_url")
    op.drop_column("canvas_items", "evidence_status")
    op.drop_column("market_sizings", "evidence_status")
    op.drop_column("market_sizings", "market_opportunities")
    op.drop_column("market_sizings", "research_sources")
    op.drop_column("competitors", "evidence_status")
    op.drop_column("competitors", "source_notes")
    op.drop_column("competitors", "target_segment")
    op.drop_index("idx_market_segments_venture", table_name="market_segments")
    op.drop_table("market_segments")
    op.drop_table("industry_analyses")
