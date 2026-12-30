from datetime import datetime, timezone

from fastapi import Cookie, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import hash_session_token
from app.db.session import get_db
from app.models import LearnerProfile, User, UserSession


def get_current_user(
    session_token: str | None = Cookie(default=None, alias="ej_session"),
    db: Session = Depends(get_db),
) -> User:
    if not session_token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="请先登录。")

    token_hash = hash_session_token(session_token)
    session = db.scalar(
        select(UserSession).where(
            UserSession.token_hash == token_hash,
            UserSession.revoked_at.is_(None),
        )
    )
    if session is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="登录状态已失效。")

    expires_at = session.expires_at
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)
    if expires_at <= datetime.now(timezone.utc):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="登录已过期，请重新登录。")

    user = db.get(User, session.user_id)
    if user is None or not user.is_active:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="账号不可用。")
    return user


def require_password_changed(user: User = Depends(get_current_user)) -> User:
    if user.must_change_password:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="请先修改初始密码后再使用此功能。",
        )
    return user


def require_onboarding_complete(
    user: User = Depends(require_password_changed),
    db: Session = Depends(get_db),
) -> User:
    profile = db.scalar(select(LearnerProfile).where(LearnerProfile.user_id == user.id))
    if profile is None or profile.gender is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="请先完成首次设置：选择性别并确认故事主角。",
        )
    return user


def require_admin(user: User = Depends(require_onboarding_complete)) -> User:
    if user.role not in {"super_admin", "admin"}:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="只有管理员可以执行此操作。")
    return user


def require_super_admin(user: User = Depends(require_onboarding_complete)) -> User:
    if user.role != "super_admin" or user.username.casefold() != "leon":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="只有 Leon 最高权限管理员可以执行此操作。")
    return user
