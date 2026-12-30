from sqlalchemy import select
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool
from sqlalchemy import create_engine
from fastapi.testclient import TestClient

from app.core.security import verify_password
from app.db.base import Base
from app.db.session import get_db
from app.main import app
from app.models import LearnerProfile, User


def setup_database():
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(engine)
    return engine


def client_for(engine):
    def override_db():
        with Session(engine) as db:
            yield db
    app.dependency_overrides[get_db] = override_db
    return TestClient(app)


def test_public_registration_creates_only_regular_user_and_profile():
    engine = setup_database()
    client = client_for(engine)
    try:
        response = client.post("/api/auth/register", json={
            "username": "new_learner", "password": "a-strong-password", "email": "TEST@example.com"
        })
        assert response.status_code == 201
        assert response.json() == {
            "username": "new_learner", "is_admin": False, "role": "learner", "must_change_password": False
        }
        with Session(engine) as db:
            user = db.scalar(select(User).where(User.username == "new_learner"))
            assert user is not None and user.is_admin is False
            assert user.must_change_password is False and user.email == "test@example.com"
            assert verify_password("a-strong-password", user.password_hash)
            profile = db.scalar(select(LearnerProfile).where(LearnerProfile.user_id == user.id))
            assert profile is not None and profile.display_name == "new_learner"
    finally:
        app.dependency_overrides.clear()
        engine.dispose()


def test_registration_rejects_duplicate_username_case_insensitively():
    engine = setup_database()
    with Session(engine) as db:
        db.add(User(username="Learner", password_hash="not-used"))
        db.commit()
    client = client_for(engine)
    try:
        response = client.post("/api/auth/register", json={
            "username": "learner", "password": "a-strong-password"
        })
        assert response.status_code == 409
    finally:
        app.dependency_overrides.clear()
        engine.dispose()


def test_registration_cannot_claim_reserved_admin_username():
    engine = setup_database()
    client = client_for(engine)
    try:
        response = client.post("/api/auth/register", json={
            "username": "lEoN", "password": "a-strong-password", "is_admin": True
        })
        assert response.status_code == 409
    finally:
        app.dependency_overrides.clear()
        engine.dispose()


def test_registration_rejects_short_password_and_invalid_username():
    engine = setup_database()
    client = client_for(engine)
    try:
        weak = client.post("/api/auth/register", json={"username": "learner", "password": "short"})
        invalid = client.post("/api/auth/register", json={
            "username": "bad name", "password": "a-strong-password"
        })
        assert weak.status_code == 422 and invalid.status_code == 422
    finally:
        app.dependency_overrides.clear()
        engine.dispose()



def test_public_registration_cannot_escalate_role_or_admin_flag():
    engine = setup_database()
    client = client_for(engine)
    try:
        response = client.post("/api/auth/register", json={
            "username": "role_hacker",
            "password": "a-strong-password",
            "role": "super_admin",
            "is_admin": True,
        })
        assert response.status_code == 201
        assert response.json()["role"] == "learner"
        assert response.json()["is_admin"] is False
        with Session(engine) as db:
            user = db.scalar(select(User).where(User.username == "role_hacker"))
            assert user is not None
            assert user.role == "learner"
            assert user.is_admin is False
    finally:
        app.dependency_overrides.clear()
        engine.dispose()
