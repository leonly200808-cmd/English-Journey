from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.api.dependencies.auth import require_admin, require_super_admin
from app.core.security import create_temporary_password, hash_password
from app.db.session import get_db
from app.models import LearnerProfile, User, UserSession

router = APIRouter(prefix="/admin", tags=["admin"])


class PasswordResetRequest(BaseModel):
    username: str = Field(min_length=1, max_length=32)


class PasswordResetResponse(BaseModel):
    username: str
    temporary_password: str
    must_change_password: bool
    revoked_sessions: int


class AccountCreateRequest(BaseModel):
    username: str = Field(min_length=3, max_length=32, pattern=r"^[A-Za-z0-9_-]+$")
    password: str = Field(min_length=10, max_length=256)
    email: str | None = Field(default=None, max_length=320)
    role: str = Field(default="learner", pattern=r"^(learner|admin)$")


class AccountResponse(BaseModel):
    username: str
    role: str
    is_admin: bool


@router.get("/users", response_model=list[AccountResponse])
def list_managed_accounts(
    admin: User = Depends(require_super_admin),
    db: Session = Depends(get_db),
) -> list[AccountResponse]:
    users = db.scalars(
        select(User).where(User.role == "admin").order_by(func.lower(User.username))
    ).all()
    return [
        AccountResponse(username=user.username, role=user.role, is_admin=True)
        for user in users
    ]


@router.post("/users", response_model=AccountResponse, status_code=status.HTTP_201_CREATED)
def create_account(
    payload: AccountCreateRequest,
    admin: User = Depends(require_super_admin),
    db: Session = Depends(get_db),
) -> AccountResponse:
    username = payload.username.strip()
    normalized = username.casefold()
    if normalized == "leon":
        raise HTTPException(status_code=409, detail="Leon 是系统保留的最高权限账号。")
    if db.scalar(select(User).where(func.lower(User.username) == normalized)) is not None:
        raise HTTPException(status_code=409, detail="这个用户名已被使用。")

    email = payload.email.strip().lower() if payload.email else None
    if email == "":
        email = None
    if email and db.scalar(select(User).where(func.lower(User.email) == email)) is not None:
        raise HTTPException(status_code=409, detail="这个邮箱已被其他账号使用。")

    user = User(
        username=username,
        email=email,
        password_hash=hash_password(payload.password),
        role=payload.role,
        is_admin=payload.role in {"super_admin", "admin"},
        must_change_password=True,
        is_active=True,
    )
    db.add(user)
    db.flush()
    db.add(LearnerProfile(user_id=user.id, display_name=username))
    db.commit()
    return AccountResponse(username=user.username, role=user.role, is_admin=user.is_admin)


@router.delete("/users/{username}", status_code=status.HTTP_204_NO_CONTENT)
def delete_secondary_admin(
    username: str,
    admin: User = Depends(require_super_admin),
    db: Session = Depends(get_db),
) -> None:
    target = db.scalar(select(User).where(func.lower(User.username) == username.strip().casefold()))
    if target is None:
        raise HTTPException(status_code=404, detail="找不到这个账号。")
    if target.role != "admin":
        raise HTTPException(status_code=403, detail="此功能只能删除二级管理员账号。")
    if target.username.casefold() == "leon" or target.id == admin.id:
        raise HTTPException(status_code=403, detail="不能删除最高权限管理员。")
    db.delete(target)
    db.commit()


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
    user = db.scalar(select(User).where(func.lower(User.username) == payload.username.strip().casefold()))
    if user is None:
        raise HTTPException(status_code=404, detail="找不到这个用户账号。")
    if user.role != "learner":
        raise HTTPException(status_code=403, detail="此功能只能重置普通用户，不能重置管理员账号。")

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
