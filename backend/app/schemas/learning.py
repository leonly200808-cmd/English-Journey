from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

Skill = Literal[
    "vocabulary", "grammar", "listening", "speaking",
    "reading", "writing", "pronunciation",
]


class LearningPlanRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    status: str
    daily_target_minutes: int
    start_date: datetime | None


class LearningOverviewResponse(BaseModel):
    has_plan: bool
    active_plan: LearningPlanRead | None
    assessment_status: str
    evidence_count: int
    word_review_count: int
    due_review_count: int
    daily_target_minutes: int = Field(default=60, ge=10, le=240)


class EvidenceCreate(BaseModel):
    event_type: Literal[
        "task_attempt", "answer_correction", "word_lookup",
        "audio_attempt", "speech_attempt", "writing_attempt",
    ]
    skill: Skill | None = None
    scenario_key: str | None = Field(default=None, max_length=80)
    item_key: str | None = Field(default=None, max_length=120)
    prompt_text: str | None = Field(default=None, max_length=5000)
    response_text: str | None = Field(default=None, max_length=5000)
    is_correct: bool | None = None
    duration_seconds: int | None = Field(default=None, ge=0, le=86400)


class EvidenceRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    event_type: str
    skill: str | None
    scenario_key: str | None
    item_key: str | None
    is_correct: bool | None
    duration_seconds: int | None
    created_at: datetime


class WordLookupCreate(BaseModel):
    word: str = Field(min_length=1, max_length=120)
    phonetic: str | None = Field(default=None, max_length=160)
    meaning_zh: str | None = Field(default=None, max_length=500)
    context: str | None = Field(default=None, max_length=5000)


class WordReviewRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    word: str
    phonetic: str | None
    meaning_zh: str | None
    latest_context: str | None
    lookup_count: int
    status: str
    next_review_at: datetime | None
