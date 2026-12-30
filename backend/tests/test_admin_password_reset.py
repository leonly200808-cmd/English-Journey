from datetime import datetime, timedelta, timezone

from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.api.dependencies.auth import require_admin
from app.db.base import Base
from app.db.session import get_db
from app.main import app
from app.models import User, UserSession
from app.core.security import hash_password, hash_session_token, verify_password


def setup_database():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    return engine


def test_admin_can_reset_regular_user_password_and_revoke_sessions() -> None:
    engine = setup_database()
    with Session(engine) as db:
        admin = User(username="Leon", password_hash=hash_password("admin-password"), is_admin=True, role="super_admin")
        learner = User(username="friend", password_hash=hash_password("old-password"))
        db.add_all([admin, learner])
        db.flush()
        db.add(UserSession(
            user_id=learner.id,
            token_hash=hash_session_token("old-session-token"),
            expires_at=datetime.now(timezone.utc) + timedelta(days=2),
        ))
        db.commit()
        admin_id = admin.id
        learner_id = learner.id

    def override_db():
        with Session(engine) as db:
            yield db

    def override_admin():
        with Session(engine) as db:
            return db.get(User, admin_id)

    app.dependency_overrides[get_db] = override_db
    app.dependency_overrides[require_admin] = override_admin
    try:
        response = TestClient(app).post(
            "/api/admin/users/reset-password",
            json={"username": "friend"},
        )
        assert response.status_code == 200
        result = response.json()
        assert result["username"] == "friend"
        assert result["must_change_password"] is True
        assert result["revoked_sessions"] == 1
        assert verify_password(result["temporary_password"], hash_in_database(engine, learner_id))
        with Session(engine) as db:
            session = db.scalar(select(UserSession).where(UserSession.user_id == learner_id))
            assert session is not None and session.revoked_at is not None
    finally:
        app.dependency_overrides.clear()
        engine.dispose()


def hash_in_database(engine, user_id: int) -> str:
    with Session(engine) as db:
        user = db.get(User, user_id)
        assert user is not None
        assert user.must_change_password is True
        return user.password_hash


def test_admin_reset_cannot_be_used_on_another_admin() -> None:
    engine = setup_database()
    with Session(engine) as db:
        admin = User(username="Leon", password_hash=hash_password("admin-password"), is_admin=True, role="super_admin")
        second_admin = User(username="co-admin", password_hash=hash_password("other-password"), is_admin=True, role="admin")
        db.add_all([admin, second_admin])
        db.commit()
        admin_id = admin.id

    def override_db():
        with Session(engine) as db:
            yield db

    def override_admin():
        with Session(engine) as db:
            return db.get(User, admin_id)

    app.dependency_overrides[get_db] = override_db
    app.dependency_overrides[require_admin] = override_admin
    try:
        response = TestClient(app).post(
            "/api/admin/users/reset-password",
            json={"username": "co-admin"},
        )
        assert response.status_code == 403
    finally:
        app.dependency_overrides.clear()
        engine.dispose()


def test_non_admin_cannot_call_password_reset() -> None:
    engine = setup_database()
    with Session(engine) as db:
        learner = User(username="friend", password_hash=hash_password("old-password"))
        db.add(learner)
        db.commit()

    def override_db():
        with Session(engine) as db:
            yield db

    from app.api.dependencies.auth import get_current_user

    def override_learner():
        with Session(engine) as db:
            return db.scalar(select(User).where(User.username == "friend"))

    app.dependency_overrides[get_db] = override_db
    app.dependency_overrides[get_current_user] = override_learner
    try:
        response = TestClient(app).post(
            "/api/admin/users/reset-password",
            json={"username": "friend"},
        )
        assert response.status_code == 403
    finally:
        app.dependency_overrides.clear()
        engine.dispose()



def test_second_level_admin_can_reset_regular_user_but_cannot_reset_admin():
    from app.api.dependencies.auth import get_current_user

    engine = setup_database()
    with Session(engine) as db:
        second_admin = User(username="helper", password_hash=hash_password("admin-password"), is_admin=True, role="admin")
        learner = User(username="friend", password_hash=hash_password("old-password"))
        db.add_all([second_admin, learner])
        db.commit()
        second_admin_id = second_admin.id

    def override_db():
        with Session(engine) as db:
            yield db

    def override_admin():
        with Session(engine) as db:
            return db.get(User, second_admin_id)

    app.dependency_overrides[get_db] = override_db
    app.dependency_overrides[get_current_user] = override_admin
    try:
        response = TestClient(app).post("/api/admin/users/reset-password", json={"username": "friend"})
        assert response.status_code == 200
        assert response.json()["must_change_password"] is True
        forbidden = TestClient(app).post("/api/admin/users/reset-password", json={"username": "helper"})
        assert forbidden.status_code == 403
    finally:
        app.dependency_overrides.clear()
        engine.dispose()


def test_second_level_admin_cannot_create_accounts():
    from app.api.routes.admin import create_account, AccountCreateRequest
    from app.api.dependencies.auth import get_current_user

    engine = setup_database()
    with Session(engine) as db:
        second_admin = User(username="helper", password_hash=hash_password("admin-password"), is_admin=True, role="admin")
        db.add(second_admin)
        db.commit()
        second_admin_id = second_admin.id

    def override_db():
        with Session(engine) as db:
            yield db

    def override_user():
        with Session(engine) as db:
            return db.get(User, second_admin_id)

    app.dependency_overrides[get_db] = override_db
    app.dependency_overrides[get_current_user] = override_user
    try:
        response = TestClient(app).post("/api/admin/users", json={
            "username": "newuser", "password": "a-strong-password", "role": "learner"
        })
        assert response.status_code == 403
    finally:
        app.dependency_overrides.clear()
        engine.dispose()


def test_only_super_admin_can_delete_secondary_admin_and_cannot_delete_learner():
    from app.api.dependencies.auth import get_current_user

    engine = setup_database()
    with Session(engine) as db:
        leon = User(username="Leon", password_hash=hash_password("admin-password"), is_admin=True, role="super_admin")
        helper = User(username="helper", password_hash=hash_password("admin-password"), is_admin=True, role="admin")
        learner = User(username="friend", password_hash=hash_password("learner-password"))
        db.add_all([leon, helper, learner])
        db.commit()
        leon_id = leon.id

    def override_db():
        with Session(engine) as db:
            yield db

    def override_super_admin():
        with Session(engine) as db:
            return db.get(User, leon_id)

    app.dependency_overrides[get_db] = override_db
    app.dependency_overrides[get_current_user] = override_super_admin
    try:
        client = TestClient(app)
        forbidden = client.delete("/api/admin/users/friend")
        assert forbidden.status_code == 403
        deleted = client.delete("/api/admin/users/helper")
        assert deleted.status_code == 204
        with Session(engine) as db:
            assert db.scalar(select(User).where(User.username == "helper")) is None
            assert db.scalar(select(User).where(User.username == "Leon")) is not None
    finally:
        app.dependency_overrides.clear()
        engine.dispose()
