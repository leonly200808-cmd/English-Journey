from datetime import datetime

from sqlalchemy import (
    CheckConstraint, DateTime, ForeignKey, Index, Integer, String, Text, UniqueConstraint, func
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class LearningPlan(Base):
    __tablename__ = "learning_plans"
    __table_args__ = (
        CheckConstraint("status IN ('draft', 'active', 'paused', 'completed')", name="valid_plan_status"),
        CheckConstraint("daily_target_minutes BETWEEN 10 AND 240", name="valid_daily_target"),
        Index("ix_learning_plans_owner_status", "user_id", "status"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    title: Mapped[str] = mapped_column(String(120), default="我的英语学习计划", nullable=False)
    status: Mapped[str] = mapped_column(String(20), default="draft", nullable=False)
    daily_target_minutes: Mapped[int] = mapped_column(Integer, default=60, nullable=False)
    start_date: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)


class AssessmentSession(Base):
    __tablename__ = "assessment_sessions"
    __table_args__ = (
        CheckConstraint("assessment_type IN ('placement', 'progress_check')", name="valid_assessment_type"),
        CheckConstraint("status IN ('draft', 'in_progress', 'completed', 'abandoned')", name="valid_assessment_status"),
        Index("ix_assessments_owner_status", "user_id", "status"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    assessment_type: Mapped[str] = mapped_column(String(20), default="placement", nullable=False)
    status: Mapped[str] = mapped_column(String(20), default="draft", nullable=False)
    current_stage: Mapped[str] = mapped_column(String(40), default="getting_started", nullable=False)
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)


class LearningEvidence(Base):
    __tablename__ = "learning_evidence"
    __table_args__ = (
        CheckConstraint(
            "skill IS NULL OR skill IN ('vocabulary', 'grammar', 'listening', 'speaking', 'reading', 'writing', 'pronunciation')",
            name="valid_evidence_skill",
        ),
        CheckConstraint(
            "event_type IN ('task_attempt', 'answer_correction', 'word_lookup', 'audio_attempt', 'speech_attempt', 'writing_attempt')",
            name="valid_evidence_event",
        ),
        Index("ix_learning_evidence_owner_created", "user_id", "created_at"),
        Index("ix_learning_evidence_owner_skill", "user_id", "skill"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    assessment_session_id: Mapped[int | None] = mapped_column(ForeignKey("assessment_sessions.id", ondelete="SET NULL"), nullable=True)
    event_type: Mapped[str] = mapped_column(String(30), nullable=False)
    skill: Mapped[str | None] = mapped_column(String(20), nullable=True)
    scenario_key: Mapped[str | None] = mapped_column(String(80), nullable=True)
    item_key: Mapped[str | None] = mapped_column(String(120), nullable=True)
    prompt_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    response_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_correct: Mapped[bool | None] = mapped_column(nullable=True)
    duration_seconds: Mapped[int | None] = mapped_column(Integer, nullable=True)
    details_json: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)


class WordReviewItem(Base):
    __tablename__ = "word_review_items"
    __table_args__ = (
        CheckConstraint("lookup_count >= 1", name="valid_lookup_count"),
        CheckConstraint("status IN ('new', 'reviewing', 'mastered')", name="valid_word_review_status"),
        UniqueConstraint("user_id", "word", name="uq_word_review_owner_word"),
        Index("ix_word_review_owner_status", "user_id", "status"),
        Index("ix_word_review_due", "user_id", "next_review_at"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    word: Mapped[str] = mapped_column(String(120), nullable=False)
    phonetic: Mapped[str | None] = mapped_column(String(160), nullable=True)
    meaning_zh: Mapped[str | None] = mapped_column(String(500), nullable=True)
    latest_context: Mapped[str | None] = mapped_column(Text, nullable=True)
    lookup_count: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    status: Mapped[str] = mapped_column(String(20), default="new", nullable=False)
    last_lookup_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    last_reviewed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    next_review_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
