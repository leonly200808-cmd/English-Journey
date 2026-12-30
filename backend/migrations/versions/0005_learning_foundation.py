"""Add owner-scoped learning plans, assessments, evidence and word review."""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "0005_learning_foundation"
down_revision: Union[str, None] = "0004_remove_separate_experience_character"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "learning_plans",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("title", sa.String(length=120), nullable=False, server_default="我的英语学习计划"),
        sa.Column("status", sa.String(length=20), nullable=False, server_default="draft"),
        sa.Column("daily_target_minutes", sa.Integer(), nullable=False, server_default="60"),
        sa.Column("start_date", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.CheckConstraint("status IN ('draft', 'active', 'paused', 'completed')", name="ck_learning_plans_valid_plan_status"),
        sa.CheckConstraint("daily_target_minutes BETWEEN 10 AND 240", name="ck_learning_plans_valid_daily_target"),
    )
    op.create_index("ix_learning_plans_owner_status", "learning_plans", ["user_id", "status"])

    op.create_table(
        "assessment_sessions",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("assessment_type", sa.String(length=20), nullable=False, server_default="placement"),
        sa.Column("status", sa.String(length=20), nullable=False, server_default="draft"),
        sa.Column("current_stage", sa.String(length=40), nullable=False, server_default="getting_started"),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.CheckConstraint("assessment_type IN ('placement', 'progress_check')", name="ck_assessment_sessions_valid_assessment_type"),
        sa.CheckConstraint("status IN ('draft', 'in_progress', 'completed', 'abandoned')", name="ck_assessment_sessions_valid_assessment_status"),
    )
    op.create_index("ix_assessments_owner_status", "assessment_sessions", ["user_id", "status"])

    op.create_table(
        "learning_evidence",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("assessment_session_id", sa.Integer(), sa.ForeignKey("assessment_sessions.id", ondelete="SET NULL"), nullable=True),
        sa.Column("event_type", sa.String(length=30), nullable=False),
        sa.Column("skill", sa.String(length=20), nullable=True),
        sa.Column("scenario_key", sa.String(length=80), nullable=True),
        sa.Column("item_key", sa.String(length=120), nullable=True),
        sa.Column("prompt_text", sa.Text(), nullable=True),
        sa.Column("response_text", sa.Text(), nullable=True),
        sa.Column("is_correct", sa.Boolean(), nullable=True),
        sa.Column("duration_seconds", sa.Integer(), nullable=True),
        sa.Column("details_json", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.CheckConstraint("skill IS NULL OR skill IN ('vocabulary', 'grammar', 'listening', 'speaking', 'reading', 'writing', 'pronunciation')", name="ck_learning_evidence_valid_evidence_skill"),
        sa.CheckConstraint("event_type IN ('task_attempt', 'answer_correction', 'word_lookup', 'audio_attempt', 'speech_attempt', 'writing_attempt')", name="ck_learning_evidence_valid_evidence_event"),
    )
    op.create_index("ix_learning_evidence_owner_created", "learning_evidence", ["user_id", "created_at"])
    op.create_index("ix_learning_evidence_owner_skill", "learning_evidence", ["user_id", "skill"])

    op.create_table(
        "word_review_items",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("word", sa.String(length=120), nullable=False),
        sa.Column("phonetic", sa.String(length=160), nullable=True),
        sa.Column("meaning_zh", sa.String(length=500), nullable=True),
        sa.Column("latest_context", sa.Text(), nullable=True),
        sa.Column("lookup_count", sa.Integer(), nullable=False, server_default="1"),
        sa.Column("status", sa.String(length=20), nullable=False, server_default="new"),
        sa.Column("last_lookup_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("last_reviewed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("next_review_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.CheckConstraint("lookup_count >= 1", name="ck_word_review_items_valid_lookup_count"),
        sa.CheckConstraint("status IN ('new', 'reviewing', 'mastered')", name="ck_word_review_items_valid_word_review_status"),
        sa.UniqueConstraint("user_id", "word", name="uq_word_review_owner_word"),
    )
    op.create_index("ix_word_review_owner_status", "word_review_items", ["user_id", "status"])
    op.create_index("ix_word_review_due", "word_review_items", ["user_id", "next_review_at"])


def downgrade() -> None:
    op.drop_table("word_review_items")
    op.drop_table("learning_evidence")
    op.drop_table("assessment_sessions")
    op.drop_table("learning_plans")
