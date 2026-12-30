from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.dependencies.auth import require_admin
from app.core.security import create_temporary_password, hash_password
from app.db.session import get_db
from app.models import User, UserSession

router = APIRouter(prefix="/admin", tags=["admin"])


class PasswordResetRequest(BaseModel):
    username: str = Field(min_length=1, max_length=32)


class PasswordResetResponse(BaseModel):
    username: str
    temporary_password: str
    must_change_password: bool
    revoked_sessions: int


@router.post(
    "/users/reset-password",
    response_model=PasswordResetResponse,
    status_code=status.HTTP_200_OK,
)
def reset_regular_user_password(
    payload: PasswordResetRequest,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db),
) -> PasswordResetResponse:
    user = db.scalar(select(User).where(User.username == payload.username.strip()))
    if user is None:
        raise HTTPException(status_code=404, detail="找不到这个用户账号。")
    if user.is_admin:
        raise HTTPException(status_code=403, detail="此功能只能重置普通用户，不能重置管理员账号。")
    if user.id == admin.id:
        raise HTTPException(status_code=403, detail="不能通过普通用户重置功能修改管理员自己的密码。")

    temporary_password = create_temporary_password()
    user.password_hash = hash_password(temporary_password)
    user.must_change_password = True

    now = datetime.now(timezone.utc)
    active_sessions = db.scalars(
        select(UserSession).where(
            UserSession.user_id == user.id,
            UserSession.revoked_at.is_(None),
        )
    ).all()
    for session in active_sessions:
        session.revoked_at = now

    db.commit()
    return PasswordResetResponse(
        username=user.username,
        temporary_password=temporary_password,
        must_change_password=True,
        revoked_sessions=len(active_sessions),
    )
