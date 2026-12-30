from datetime import datetime, timezone

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.api.dependencies.auth import require_password_changed
from app.db.session import get_db
from app.models import LearningEvidence, User, WordReviewItem
from app.schemas.learning import (
    EvidenceCreate,
    EvidenceRead,
    LearningOverviewResponse,
    WordLookupCreate,
    WordReviewRead,
)
from app.services.learning import build_learning_overview

router = APIRouter(prefix="/learning", tags=["learning"])


@router.get("/overview", response_model=LearningOverviewResponse)
def learning_overview(
    user: User = Depends(require_password_changed),
    db: Session = Depends(get_db),
) -> LearningOverviewResponse:
    return LearningOverviewResponse(**build_learning_overview(db, user.id))


@router.post("/evidence", response_model=EvidenceRead, status_code=status.HTTP_201_CREATED)
def create_learning_evidence(
    payload: EvidenceCreate,
    user: User = Depends(require_password_changed),
    db: Session = Depends(get_db),
) -> LearningEvidence:
    evidence = LearningEvidence(
        user_id=user.id,
        event_type=payload.event_type,
        skill=payload.skill,
        scenario_key=payload.scenario_key,
        item_key=payload.item_key,
        prompt_text=payload.prompt_text,
        response_text=payload.response_text,
        is_correct=payload.is_correct,
        duration_seconds=payload.duration_seconds,
    )
    db.add(evidence)
    db.commit()
    db.refresh(evidence)
    return evidence


@router.post("/words/lookup", response_model=WordReviewRead)
def record_word_lookup(
    payload: WordLookupCreate,
    user: User = Depends(require_password_changed),
    db: Session = Depends(get_db),
) -> WordReviewItem:
    word = payload.word.strip()
    normalized_word = word.casefold()
    item = db.scalar(
        select(WordReviewItem).where(
            WordReviewItem.user_id == user.id,
            func.lower(WordReviewItem.word) == normalized_word,
        )
    )
    now = datetime.now(timezone.utc)
    if item is None:
        item = WordReviewItem(
            user_id=user.id,
            word=word,
            phonetic=payload.phonetic,
            meaning_zh=payload.meaning_zh,
            latest_context=payload.context,
            lookup_count=1,
            status="new",
            last_lookup_at=now,
        )
        db.add(item)
    else:
        item.lookup_count += 1
        item.last_lookup_at = now
        item.latest_context = payload.context or item.latest_context
        item.phonetic = payload.phonetic or item.phonetic
        item.meaning_zh = payload.meaning_zh or item.meaning_zh
        if item.status == "mastered":
            item.status = "reviewing"
            item.next_review_at = now

    db.add(LearningEvidence(
        user_id=user.id,
        event_type="word_lookup",
        skill="vocabulary",
        item_key=word,
        prompt_text=payload.context,
    ))
    db.commit()
    db.refresh(item)
    return item


@router.get("/reviews", response_model=list[WordReviewRead])
def list_word_reviews(
    due_only: bool = Query(default=False),
    limit: int = Query(default=100, ge=1, le=200),
    user: User = Depends(require_password_changed),
    db: Session = Depends(get_db),
) -> list[WordReviewItem]:
    query = select(WordReviewItem).where(
        WordReviewItem.user_id == user.id,
        WordReviewItem.status != "mastered",
    )
    if due_only:
        query = query.where(
            WordReviewItem.next_review_at.is_not(None),
            WordReviewItem.next_review_at <= datetime.now(timezone.utc),
        )
    return list(db.scalars(
        query.order_by(WordReviewItem.last_lookup_at.desc()).limit(limit)
    ).all())
