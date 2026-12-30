from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.core.security import hash_password
from app.db.base import Base
from app.db.session import get_db
from app.main import app
from app.models import LearnerProfile, User


def test_initial_password_change_is_enforced_by_private_and_admin_apis():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    with Session(engine) as db:
        leon = User(
            username="Leon",
            password_hash=hash_password("initial-admin-password"),
            is_admin=True,
            role="super_admin",
            must_change_password=True,
        )
        db.add(leon)
        db.flush()
        db.add(LearnerProfile(user_id=leon.id, display_name="Leon", gender="male"))
        db.commit()

    def override_db():
        with Session(engine) as db:
            yield db

    app.dependency_overrides[get_db] = override_db
    try:
        client = TestClient(app)
        login = client.post("/api/auth/login", json={
            "username": "Leon",
            "password": "initial-admin-password",
        })
        assert login.status_code == 200
        assert login.json()["must_change_password"] is True

        blocked_admin = client.get("/api/admin/users")
        blocked_profile = client.get("/api/profile/me")
        assert blocked_admin.status_code == 403
        assert blocked_profile.status_code == 403

        changed = client.post("/api/auth/change-password", json={
            "new_password": "new-secure-admin-password",
        })
        assert changed.status_code == 200
        assert changed.json()["must_change_password"] is False

        relogin = client.post("/api/auth/login", json={
            "username": "Leon",
            "password": "new-secure-admin-password",
        })
        assert relogin.status_code == 200
        assert relogin.json()["must_change_password"] is False
        assert client.get("/api/admin/users").status_code == 200
        assert client.get("/api/profile/me").status_code == 200
    finally:
        app.dependency_overrides.clear()
        engine.dispose()
