"""Phase 3 migration: industry/business_idea, pain_points, interview_questions, and evidence_status.

Revision ID: 0002_phase3_discovery_evidence
Revises: 0001_initial_schema
Create Date: 2027-01-01
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision: str = "0002_phase3_discovery_evidence"
down_revision: Union[str, None] = "0001_initial_schema"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    bind = op.get_bind()
    is_postgres = bind.dialect.name == "postgresql"

    evidence_status_enum = sa.Enum(
        "verified",
        "partially_validated",
        "assumption",
        "unverified",
        name="evidence_status_enum",
    )
    feedback_category_enum = sa.Enum(
        "pain_point",
        "workaround",
        "feature_request",
        "pricing_signal",
        "objection",
        "other",
        name="feedback_category_enum",
    )
    evidence_source_enum = sa.Enum(
        "customer_interview",
        "external_research",
        "experiment_result",
        "founder_assumption",
        "synthetic_sample",
        name="evidence_source_enum",
    )

    if is_postgres:
        evidence_status_enum.create(bind, checkfirst=True)
        feedback_category_enum.create(bind, checkfirst=True)

    # Ventures: industry & business_idea
    op.add_column("ventures", sa.Column("industry", sa.String(length=120), nullable=True))
    op.add_column("ventures", sa.Column("business_idea", sa.String(length=2000), nullable=True))

    # Problem statements: target_audience_details & evidence management
    op.add_column("problem_statements", sa.Column("target_audience_details", sa.Text(), nullable=True))
    op.add_column(
        "problem_statements",
        sa.Column("evidence_status", evidence_status_enum, nullable=False, server_default="assumption"),
    )
    op.add_column("problem_statements", sa.Column("source_url", sa.String(length=500), nullable=True))
    op.add_column("problem_statements", sa.Column("source_notes", sa.Text(), nullable=True))

    # Customer personas: target_audience & evidence management
    op.add_column("customer_personas", sa.Column("target_audience", sa.String(length=255), nullable=True))
    op.add_column(
        "customer_personas",
        sa.Column("evidence_status", evidence_status_enum, nullable=False, server_default="assumption"),
    )
    op.add_column("customer_personas", sa.Column("source_url", sa.String(length=500), nullable=True))
    op.add_column("customer_personas", sa.Column("source_notes", sa.Text(), nullable=True))

    # Hypotheses: evidence management
    op.add_column(
        "hypotheses",
        sa.Column("evidence_status", evidence_status_enum, nullable=False, server_default="assumption"),
    )
    op.add_column("hypotheses", sa.Column("source_url", sa.String(length=500), nullable=True))
    op.add_column("hypotheses", sa.Column("source_notes", sa.Text(), nullable=True))

    # Customer interviews: categorisation, recurring tags, evidence management
    tags_type = postgresql.ARRAY(sa.Text()) if is_postgres else sa.JSON()
    op.add_column(
        "customer_interviews",
        sa.Column("feedback_category", feedback_category_enum, nullable=False, server_default="pain_point"),
    )
    op.add_column(
        "customer_interviews",
        sa.Column("recurring_problem_tags", tags_type, nullable=False, server_default="{}" if is_postgres else "[]"),
    )
    op.add_column(
        "customer_interviews",
        sa.Column("evidence_status", evidence_status_enum, nullable=False, server_default="verified"),
    )
    op.add_column("customer_interviews", sa.Column("source_url", sa.String(length=500), nullable=True))
    op.add_column("customer_interviews", sa.Column("source_notes", sa.Text(), nullable=True))

    # New table: pain_points
    op.create_table(
        "pain_points",
        sa.Column("id", sa.Uuid(as_uuid=True), primary_key=True),
        sa.Column(
            "venture_id",
            sa.Uuid(as_uuid=True),
            sa.ForeignKey("ventures.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "persona_id",
            sa.Uuid(as_uuid=True),
            sa.ForeignKey("customer_personas.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column("title", sa.String(length=180), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("category", feedback_category_enum, nullable=False, server_default="pain_point"),
        sa.Column("severity_score", sa.SmallInteger(), nullable=False, server_default="3"),
        sa.Column("frequency", sa.String(length=100), nullable=True),
        sa.Column("mentions_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("evidence_status", evidence_status_enum, nullable=False, server_default="assumption"),
        sa.Column("evidence_source", evidence_source_enum, nullable=False, server_default="founder_assumption"),
        sa.Column("source_url", sa.String(length=500), nullable=True),
        sa.Column("source_notes", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint("severity_score BETWEEN 1 AND 5", name="ck_pain_point_severity"),
        sa.CheckConstraint("mentions_count >= 0", name="ck_pain_point_mentions"),
    )
    op.create_index("idx_pain_points_venture", "pain_points", ["venture_id"])

    # New table: interview_questions
    op.create_table(
        "interview_questions",
        sa.Column("id", sa.Uuid(as_uuid=True), primary_key=True),
        sa.Column(
            "venture_id",
            sa.Uuid(as_uuid=True),
            sa.ForeignKey("ventures.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("question_text", sa.Text(), nullable=False),
        sa.Column("category", sa.String(length=50), nullable=False, server_default="problem"),
        sa.Column("rationale", sa.Text(), nullable=True),
        sa.Column("is_non_leading", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("sort_order", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("idx_interview_questions_venture", "interview_questions", ["venture_id"])


def downgrade() -> None:
    op.drop_index("idx_interview_questions_venture", table_name="interview_questions")
    op.drop_table("interview_questions")
    op.drop_index("idx_pain_points_venture", table_name="pain_points")
    op.drop_table("pain_points")

    for col in ("source_notes", "source_url", "evidence_status", "recurring_problem_tags", "feedback_category"):
        op.drop_column("customer_interviews", col)
    for col in ("source_notes", "source_url", "evidence_status"):
        op.drop_column("hypotheses", col)
    for col in ("source_notes", "source_url", "evidence_status", "target_audience"):
        op.drop_column("customer_personas", col)
    for col in ("source_notes", "source_url", "evidence_status", "target_audience_details"):
        op.drop_column("problem_statements", col)
    op.drop_column("ventures", "business_idea")
    op.drop_column("ventures", "industry")
