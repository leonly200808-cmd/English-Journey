from sqlalchemy.orm import Session

from app.repositories.learning import get_overview


def build_learning_overview(db: Session, user_id: int) -> dict[str, object]:
    """Return a deterministic, owner-scoped snapshot for the signed-in learner."""
    return get_overview(db, user_id)
