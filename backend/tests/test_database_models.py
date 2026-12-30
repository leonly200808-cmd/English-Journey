from sqlalchemy import create_engine
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.db.base import Base
from app.models import LearnerProfile, User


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
        user = User(email="learner@example.com", password_hash="argon2-hash")
        user.profile = LearnerProfile(display_name="Learner", gender="female")
        db.add(user)
        db.commit()

        saved_user = db.query(User).filter_by(email="learner@example.com").one()
        assert saved_user.profile is not None
        assert saved_user.profile.display_name == "Learner"
        assert saved_user.profile.gender == "female"

        db.add(LearnerProfile(user_id=saved_user.id, display_name="Second profile"))
        try:
            db.commit()
        except IntegrityError:
            db.rollback()
        else:
            raise AssertionError("A user must not have more than one learner profile.")
    engine.dispose()


def test_profile_gender_is_limited_to_supported_values() -> None:
    engine = make_test_engine()
    with Session(engine) as db:
        user = User(email="another@example.com", password_hash="argon2-hash")
        db.add(user)
        db.flush()
        db.add(LearnerProfile(user_id=user.id, gender="other"))
        try:
            db.commit()
        except IntegrityError:
            db.rollback()
        else:
            raise AssertionError("Unsupported gender value should be rejected.")
    engine.dispose()


def test_session_records_store_token_hash_not_plaintext() -> None:
    from app.models import UserSession

    engine = make_test_engine()
    with Session(engine) as db:
        user = User(email="session@example.com", password_hash="argon2-hash")
        db.add(user)
        db.flush()
        session = UserSession(
            user_id=user.id,
            token_hash="a" * 64,
            expires_at=__import__("datetime").datetime(2030, 1, 1),
        )
        db.add(session)
        db.commit()

        stored = db.query(UserSession).one()
        assert stored.token_hash == "a" * 64
    engine.dispose()
