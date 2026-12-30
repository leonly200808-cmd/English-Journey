from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool
from fastapi.testclient import TestClient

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


def register_and_login(client, username):
    registered = client.post("/api/auth/register", json={
        "username": username, "password": "a-strong-password"
    })
    assert registered.status_code == 201
    logged_in = client.post("/api/auth/login", json={
        "username": username, "password": "a-strong-password"
    })
    assert logged_in.status_code == 200


def test_profile_is_private_and_character_preference_is_independent_of_gender():
    engine = setup_database()
    client = client_for(engine)
    try:
        register_and_login(client, "learner_one")
        initial = client.get("/api/profile/me")
        assert initial.status_code == 200
        assert initial.json()["gender"] is None
        assert initial.json()["experience_character"] is None
        assert initial.json()["protagonist"] is None

        updated = client.patch("/api/profile/me", json={
            "display_name": "My Display Name",
            "experience_character": "male",
        })
        assert updated.status_code == 200
        assert updated.json()["display_name"] == "My Display Name"
        assert updated.json()["gender"] is None
        assert updated.json()["experience_character"] == "male"
        assert updated.json()["protagonist"] == "Leon"
        assert updated.json()["teacher"] == "Emma"

        switched = client.patch("/api/profile/me", json={"experience_character": "female"})
        assert switched.json()["protagonist"] == "Emma"
        assert switched.json()["teacher"] == "Leon"
    finally:
        app.dependency_overrides.clear()
        engine.dispose()


def test_profile_update_ignores_client_supplied_owner_id():
    engine = setup_database()
    with Session(engine) as db:
        first = User(username="first_user", password_hash="not-used")
        second = User(username="second_user", password_hash="not-used")
        db.add_all([first, second])
        db.flush()
        db.add_all([
            LearnerProfile(user_id=first.id, display_name="First"),
            LearnerProfile(user_id=second.id, display_name="Second"),
        ])
        db.commit()
        second_id = second.id

    client = client_for(engine)
    try:
        register_and_login(client, "first_user")
        response = client.patch("/api/profile/me", json={
            "user_id": second_id,
            "display_name": "Changed First",
            "experience_character": "female",
        })
        assert response.status_code == 200
        assert response.json()["display_name"] == "Changed First"
        with Session(engine) as db:
            first_profile = db.scalar(select(LearnerProfile).where(LearnerProfile.user_id == 1))
            second_profile = db.scalar(select(LearnerProfile).where(LearnerProfile.user_id == second_id))
            assert first_profile is not None and first_profile.display_name == "Changed First"
            assert second_profile is not None and second_profile.display_name == "Second"
    finally:
        app.dependency_overrides.clear()
        engine.dispose()


def test_profile_endpoints_require_login():
    engine = setup_database()
    client = client_for(engine)
    try:
        assert client.get("/api/profile/me").status_code == 401
        assert client.patch("/api/profile/me", json={"display_name": "No"}).status_code == 401
    finally:
        app.dependency_overrides.clear()
        engine.dispose()
