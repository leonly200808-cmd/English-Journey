from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app.api.dependencies.auth import require_password_changed
from app.db.session import get_db
from app.models import LearnerProfile, User

router = APIRouter(prefix="/profile", tags=["learner profile"])


class ProfileUpdateRequest(BaseModel):
    display_name: str | None = Field(default=None, min_length=1, max_length=80)
    gender: Literal["male", "female"] | None = None
    experience_character: Literal["male", "female"] | None = None


class ProfileResponse(BaseModel):
    username: str
    display_name: str
    gender: str | None
    experience_character: str | None
    protagonist: str | None
    teacher: str | None


def _get_or_create_profile(db: Session, user: User) -> LearnerProfile:
    profile = db.scalar(select(LearnerProfile).where(LearnerProfile.user_id == user.id))
    if profile is None:
        profile = LearnerProfile(user_id=user.id, display_name=user.username)
        db.add(profile)
        db.flush()
    return profile


def _response(user: User, profile: LearnerProfile) -> ProfileResponse:
    if profile.experience_character == "male":
        protagonist, teacher = "Leon", "Emma"
    elif profile.experience_character == "female":
        protagonist, teacher = "Emma", "Leon"
    else:
        protagonist, teacher = None, None
    return ProfileResponse(
        username=user.username,
        display_name=profile.display_name,
        gender=profile.gender,
        experience_character=profile.experience_character,
        protagonist=protagonist,
        teacher=teacher,
    )


@router.get("/me", response_model=ProfileResponse)
def get_my_profile(
    user: User = Depends(require_password_changed),
    db: Session = Depends(get_db),
) -> ProfileResponse:
    profile = _get_or_create_profile(db, user)
    db.commit()
    return _response(user, profile)


@router.patch("/me", response_model=ProfileResponse)
def update_my_profile(
    payload: ProfileUpdateRequest,
    user: User = Depends(require_password_changed),
    db: Session = Depends(get_db),
) -> ProfileResponse:
    profile = _get_or_create_profile(db, user)
    if "gender" in payload.model_fields_set:
        if payload.gender is None:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="请选择男或女；性别确认后不能清空。",
            )
        result = db.execute(
            update(LearnerProfile)
            .where(
                LearnerProfile.user_id == user.id,
                LearnerProfile.gender.is_(None),
            )
            .values(gender=payload.gender)
        )
        if result.rowcount != 1:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="每个账号只能选择一次性别，确认后不能修改。",
            )

    for field, value in payload.model_dump(exclude_unset=True, exclude={"gender"}).items():
        setattr(profile, field, value)
    db.commit()
    db.refresh(profile)
    return _response(user, profile)
