from datetime import datetime, timedelta, timezone

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.core.security import hash_password, hash_session_token
from app.db.base import Base
from app.db.session import get_db
from app.main import app
from app.models import LearnerProfile, User, UserSession


def setup_database():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    return engine


def make_client(engine, username: str, *, role: str = "learner", must_change_password: bool = False):
    token = f"session-for-{username}"
    with Session(engine) as db:
        user = User(
            username=username,
            password_hash=hash_password("a-strong-password"),
            role=role,
            is_admin=role in {"super_admin", "admin"},
            must_change_password=must_change_password,
        )
        db.add(user)
        db.flush()
        db.add(LearnerProfile(user_id=user.id, display_name=username))
        db.add(UserSession(
            user_id=user.id,
            token_hash=hash_session_token(token),
            expires_at=datetime.now(timezone.utc) + timedelta(days=1),
        ))
        db.commit()

    def override_db():
        with Session(engine) as db:
            yield db

    app.dependency_overrides[get_db] = override_db
    client = TestClient(app)
    client.cookies.set("ej_session", token)
    return client


def test_admin_api_is_blocked_until_permanent_gender_choice_is_saved():
    engine = setup_database()
    client = make_client(engine, "Leon", role="super_admin")
    try:
        blocked = client.get("/api/admin/users")
        assert blocked.status_code == 403
        assert "完成首次设置" in blocked.json()["detail"]

        profile = client.patch("/api/profile/me", json={"gender": "male"})
        assert profile.status_code == 200
        assert profile.json()["protagonist"] == "Leon"
        assert profile.json()["practice_partner"] == "Emma"

        allowed = client.get("/api/admin/users")
        assert allowed.status_code == 200
    finally:
        app.dependency_overrides.clear()
        engine.dispose()


def test_admin_api_stays_blocked_until_initial_password_is_changed():
    engine = setup_database()
    client = make_client(
        engine,
        "Leon",
        role="super_admin",
        must_change_password=True,
    )
    try:
        assert client.get("/api/admin/users").status_code == 403
        assert client.get("/api/profile/me").status_code == 403
    finally:
        app.dependency_overrides.clear()
        engine.dispose()


def test_profile_choice_remains_available_after_password_change_gate_is_cleared():
    engine = setup_database()
    client = make_client(engine, "new_learner")
    try:
        response = client.get("/api/profile/me")
        assert response.status_code == 200
        assert response.json()["gender"] is None
        assert response.json()["protagonist"] is None
    finally:
        app.dependency_overrides.clear()
        engine.dispose()
