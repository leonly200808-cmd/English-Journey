from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Cookie, Depends, HTTPException, Response, status
from pydantic import BaseModel, Field
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.api.dependencies.auth import get_current_user
from app.core.config import get_settings
from app.core.security import create_session_token, hash_password, hash_session_token, verify_password
from app.db.session import get_db
from app.models import LearnerProfile, LeonActivation, User, UserSession

router = APIRouter(prefix="/auth", tags=["authentication"])
SESSION_COOKIE = "ej_session"
SESSION_LIFETIME = timedelta(days=30)


class RegisterRequest(BaseModel):
    username: str = Field(min_length=3, max_length=32, pattern=r"^[A-Za-z0-9_-]+$")
    password: str = Field(min_length=10, max_length=256)
    email: str | None = Field(default=None, max_length=320)


class LoginRequest(BaseModel):
    username: str = Field(min_length=1, max_length=32)
    password: str = Field(min_length=1, max_length=256)


class PasswordChangeRequest(BaseModel):
    new_password: str = Field(min_length=10, max_length=256)


class LeonActivationRequest(BaseModel):
    activation_code: str = Field(min_length=20, max_length=128)
    new_password: str = Field(min_length=10, max_length=256)


class UserResponse(BaseModel):
    username: str
    is_admin: bool
    role: str
    must_change_password: bool


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register(payload: RegisterRequest, db: Session = Depends(get_db)) -> UserResponse:
    username = payload.username.strip()
    normalized_username = username.casefold()
    if normalized_username == "leon":
        raise HTTPException(status_code=409, detail="这个用户名已被系统保留。")

    existing_user = db.scalar(
        select(User).where(func.lower(User.username) == normalized_username)
    )
    if existing_user is not None:
        raise HTTPException(status_code=409, detail="这个用户名已被使用。")

    email = payload.email.strip().lower() if payload.email else None
    if email == "":
        email = None
    if email is not None:
        existing_email = db.scalar(select(User).where(func.lower(User.email) == email))
        if existing_email is not None:
            raise HTTPException(status_code=409, detail="这个邮箱已被其他账号使用。")

    user = User(
        username=username,
        email=email,
        password_hash=hash_password(payload.password),
        is_admin=False,
        role="learner",
        must_change_password=False,
    )
    db.add(user)
    db.flush()
    db.add(LearnerProfile(user_id=user.id, display_name=username))
    db.commit()
    return UserResponse(
        username=user.username,
        is_admin=False,
        role="learner",
        must_change_password=False,
    )


@router.post("/activate-leon", response_model=UserResponse)
def activate_leon(
    payload: LeonActivationRequest,
    response: Response,
    db: Session = Depends(get_db),
) -> UserResponse:
    """Set the owner's password using a short-lived code issued on the Mac itself."""
    now = datetime.now(timezone.utc)
    code_hash = hash_session_token(payload.activation_code.strip())
    activation = db.scalar(
        select(LeonActivation).where(
            LeonActivation.token_hash == code_hash,
            LeonActivation.used_at.is_(None),
        )
    )
    if activation is None:
        raise HTTPException(status_code=401, detail="激活码无效或已经使用，请在 Mac 上重新生成。")

    expires_at = activation.expires_at
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)
    if expires_at <= now:
        activation.used_at = now
        db.commit()
        raise HTTPException(status_code=401, detail="激活码已过期，请在 Mac 上重新生成。")

    owner = db.scalar(select(User).where(func.lower(User.username) == "leon"))
    if owner is None or owner.role != "super_admin" or not owner.is_active:
        raise HTTPException(status_code=409, detail="Leon 最高管理员账号不存在或不可用，无法激活。")

    activation.used_at = now
    owner.password_hash = hash_password(payload.new_password)
    owner.must_change_password = False
    active_sessions = db.scalars(
        select(UserSession).where(
            UserSession.user_id == owner.id,
            UserSession.revoked_at.is_(None),
        )
    ).all()
    for old_session in active_sessions:
        old_session.revoked_at = now

    token = create_session_token()
    db.add(UserSession(
        user_id=owner.id,
        token_hash=hash_session_token(token),
        expires_at=now + SESSION_LIFETIME,
    ))
    db.commit()
    response.set_cookie(
        key=SESSION_COOKIE,
        value=token,
        httponly=True,
        secure=get_settings().app_env.lower() not in {"development", "test"},
        samesite="lax",
        max_age=int(SESSION_LIFETIME.total_seconds()),
        path="/",
    )
    return UserResponse(
        username=owner.username,
        is_admin=owner.is_admin,
        role=owner.role,
        must_change_password=False,
    )


@router.post("/login", response_model=UserResponse)
def login(payload: LoginRequest, response: Response, db: Session = Depends(get_db)) -> UserResponse:
    user = db.scalar(select(User).where(func.lower(User.username) == payload.username.strip().casefold()))
    if user is None or not user.is_active or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=401, detail="账号或密码不正确。")

    token = create_session_token()
    expires_at = datetime.now(timezone.utc) + SESSION_LIFETIME
    db.add(UserSession(
        user_id=user.id,
        token_hash=hash_session_token(token),
        expires_at=expires_at,
    ))
    db.commit()

    response.set_cookie(
        key=SESSION_COOKIE,
        value=token,
        httponly=True,
        secure=get_settings().app_env.lower() not in {"development", "test"},
        samesite="lax",
        max_age=int(SESSION_LIFETIME.total_seconds()),
        path="/",
    )
    return UserResponse(
        username=user.username,
        is_admin=user.is_admin,
        role=user.role,
        must_change_password=user.must_change_password,
    )


@router.get("/me", response_model=UserResponse)
def get_me(user: User = Depends(get_current_user)) -> UserResponse:
    return UserResponse(
        username=user.username,
        is_admin=user.is_admin,
        role=user.role,
        must_change_password=user.must_change_password,
    )


@router.post("/logout", status_code=204)
def logout(
    response: Response,
    session_token: str | None = Cookie(default=None, alias=SESSION_COOKIE),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Response:
    if session_token:
        token_hash = hash_session_token(session_token)
        session = db.scalar(select(UserSession).where(
            UserSession.user_id == user.id,
            UserSession.token_hash == token_hash,
            UserSession.revoked_at.is_(None),
        ))
        if session is not None:
            session.revoked_at = datetime.now(timezone.utc)
            db.commit()
    response.delete_cookie(SESSION_COOKIE, path="/", httponly=True, samesite="lax")
    return response


@router.post("/change-password", response_model=UserResponse)
def change_password(
    payload: PasswordChangeRequest,
    response: Response,
    session_token: str | None = Cookie(default=None, alias=SESSION_COOKIE),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> UserResponse:
    user.password_hash = hash_password(payload.new_password)
    user.must_change_password = False
    sessions = db.scalars(select(UserSession).where(
        UserSession.user_id == user.id,
        UserSession.revoked_at.is_(None),
    )).all()
    now = datetime.now(timezone.utc)
    for session in sessions:
        session.revoked_at = now
    db.commit()
    response.delete_cookie(SESSION_COOKIE, path="/", httponly=True, samesite="lax")
    return UserResponse(
        username=user.username,
        is_admin=user.is_admin,
        role=user.role,
        must_change_password=False,
    )
