from datetime import datetime, timezone

from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.db.base import Base
from app.models import AssessmentSession, LearningEvidence, LearningPlan, User, WordReviewItem
from app.repositories.learning import get_overview


def make_engine():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    return engine


def test_learning_overview_is_scoped_to_authenticated_owner():
    engine = make_engine()
    with Session(engine) as db:
        first = User(username="first-learner", password_hash="hash")
        second = User(username="second-learner", password_hash="hash")
        db.add_all([first, second])
        db.flush()
        db.add_all([
            LearningPlan(user_id=first.id, status="active", daily_target_minutes=60),
            AssessmentSession(user_id=first.id, status="in_progress"),
            LearningEvidence(user_id=first.id, event_type="task_attempt", skill="speaking"),
            LearningEvidence(user_id=second.id, event_type="task_attempt", skill="reading"),
            WordReviewItem(
                user_id=first.id,
                word="available",
                latest_context="Is this seat available?",
                lookup_count=2,
                next_review_at=datetime(2020, 1, 1, tzinfo=timezone.utc),
            ),
            WordReviewItem(user_id=second.id, word="quiet"),
        ])
        db.commit()

        overview = get_overview(db, first.id)
        assert overview["has_plan"] is True
        assert overview["assessment_status"] == "in_progress"
        assert overview["evidence_count"] == 1
        assert overview["word_review_count"] == 1
        assert overview["due_review_count"] == 1
        assert overview["daily_target_minutes"] == 60
    engine.dispose()


def test_empty_learner_overview_has_no_fake_plan_or_activity():
    engine = make_engine()
    with Session(engine) as db:
        learner = User(username="empty-learner", password_hash="hash")
        db.add(learner)
        db.commit()

        overview = get_overview(db, learner.id)
        assert overview["has_plan"] is False
        assert overview["active_plan"] is None
        assert overview["assessment_status"] == "not_started"
        assert overview["evidence_count"] == 0
        assert overview["word_review_count"] == 0
        assert overview["daily_target_minutes"] == 60
    engine.dispose()
