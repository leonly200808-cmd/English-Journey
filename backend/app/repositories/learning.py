from datetime import datetime, timezone

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import AssessmentSession, LearningEvidence, LearningPlan, WordReviewItem


def get_overview(db: Session, user_id: int) -> dict[str, object]:
    plan = db.scalar(
        select(LearningPlan)
        .where(LearningPlan.user_id == user_id, LearningPlan.status == "active")
        .order_by(LearningPlan.created_at.desc())
    )
    latest_assessment = db.scalar(
        select(AssessmentSession.status)
        .where(AssessmentSession.user_id == user_id)
        .order_by(AssessmentSession.created_at.desc())
    )
    evidence_count = db.scalar(
        select(func.count(LearningEvidence.id)).where(LearningEvidence.user_id == user_id)
    ) or 0
    word_count = db.scalar(
        select(func.count(WordReviewItem.id)).where(WordReviewItem.user_id == user_id)
    ) or 0
    due_count = db.scalar(
        select(func.count(WordReviewItem.id)).where(
            WordReviewItem.user_id == user_id,
            WordReviewItem.status != "mastered",
            WordReviewItem.next_review_at <= datetime.now(timezone.utc),
        )
    ) or 0
    return {
        "has_plan": plan is not None,
        "active_plan": plan,
        "assessment_status": latest_assessment or "not_started",
        "evidence_count": evidence_count,
        "word_review_count": word_count,
        "due_review_count": due_count,
        "daily_target_minutes": plan.daily_target_minutes if plan else 60,
    }
