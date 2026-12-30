from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.dependencies.auth import require_password_changed
from app.db.session import get_db
from app.models import User
from app.schemas.learning import LearningOverviewResponse
from app.services.learning import build_learning_overview

router = APIRouter(prefix="/learning", tags=["learning"])


@router.get("/overview", response_model=LearningOverviewResponse)
def learning_overview(
    user: User = Depends(require_password_changed),
    db: Session = Depends(get_db),
) -> LearningOverviewResponse:
    return LearningOverviewResponse(**build_learning_overview(db, user.id))
