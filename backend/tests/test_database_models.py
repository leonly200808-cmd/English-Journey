from datetime import datetime

import pytest
from sqlalchemy import create_engine
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.db.base import Base
from app.models import LearnerProfile, User, UserSession


def make_test_engine():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    return engine


def test_user_profile_relationship_and_unique_owner() -> None:
    engine = make_test_engine()
    with Session(engine) as db:
        user = User(username="learner", email="learner@example.com", password_hash="argon2-hash")
        user.profile = LearnerProfile(display_name="Learner", gender="female")
        db.add(user)
        db.commit()

        saved_user = db.query(User).filter_by(username="learner").one()
        assert saved_user.profile is not None
        assert saved_user.profile.display_name == "Learner"
        assert saved_user.profile.gender == "female"

        db.add(LearnerProfile(user_id=saved_user.id, display_name="Second profile"))
        with pytest.raises(IntegrityError):
            db.commit()
        db.rollback()
    engine.dispose()


def test_profile_gender_is_limited_to_supported_values() -> None:
    engine = make_test_engine()
    with Session(engine) as db:
        user = User(username="another", password_hash="argon2-hash")
        db.add(user)
        db.flush()
        db.add(LearnerProfile(user_id=user.id, gender="other"))
        with pytest.raises(IntegrityError):
            db.commit()
        db.rollback()
    engine.dispose()


def test_session_records_store_token_hash_not_plaintext() -> None:
    engine = make_test_engine()
    with Session(engine) as db:
        user = User(username="session-user", password_hash="argon2-hash")
        db.add(user)
        db.flush()
        db.add(UserSession(
            user_id=user.id,
            token_hash="a" * 64,
            expires_at=datetime(2030, 1, 1),
        ))
        db.commit()
        stored = db.query(UserSession).one()
        assert stored.token_hash == "a" * 64
    engine.dispose()


def test_leon_is_highest_privilege_admin_and_requires_password_change() -> None:
    engine = make_test_engine()
    with Session(engine) as db:
        admin = User(
            username="Leon",
            password_hash="argon2-hash",
            is_admin=True,
            must_change_password=True,
        )
        db.add(admin)
        db.commit()
        saved = db.query(User).filter_by(username="Leon").one()
        assert saved.is_admin is True
        assert saved.must_change_password is True
    engine.dispose()


def test_regular_users_are_not_admins_by_default() -> None:
    engine = make_test_engine()
    with Session(engine) as db:
        learner = User(username="new-learner", password_hash="argon2-hash")
        db.add(learner)
        db.commit()
        saved = db.query(User).filter_by(username="new-learner").one()
        assert saved.is_admin is False
        assert saved.must_change_password is False
    engine.dispose()


def test_username_must_be_unique() -> None:
    engine = make_test_engine()
    with Session(engine) as db:
        db.add_all([
            User(username="duplicate", password_hash="hash-one"),
            User(username="duplicate", password_hash="hash-two"),
        ])
        with pytest.raises(IntegrityError):
            db.commit()
        db.rollback()
    engine.dispose()
