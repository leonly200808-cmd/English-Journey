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


def test_gender_choice_permanently_determines_story_protagonist_and_practice_partner():
    engine = setup_database()
    client = client_for(engine)
    try:
        register_and_login(client, "learner_one")
        initial = client.get("/api/profile/me")
        assert initial.status_code == 200
        assert initial.json()["gender"] is None
        assert initial.json()["protagonist"] is None
        assert initial.json()["practice_partner"] is None
        assert "experience_character" not in initial.json()

        selected = client.patch("/api/profile/me", json={"gender": "male"})
        assert selected.status_code == 200
        assert selected.json()["gender"] == "male"
        assert selected.json()["protagonist"] == "Leon"
        assert selected.json()["practice_partner"] == "Emma"

        changed = client.patch("/api/profile/me", json={"gender": "female"})
        assert changed.status_code == 409
        repeated = client.patch("/api/profile/me", json={"gender": "male"})
        assert repeated.status_code == 409
        cleared = client.patch("/api/profile/me", json={"gender": None})
        assert cleared.status_code == 422

        # Legacy preference payloads are ignored and cannot switch the saved story identity.
        legacy_switch = client.patch("/api/profile/me", json={"experience_character": "female"})
        assert legacy_switch.status_code == 200
        assert legacy_switch.json()["gender"] == "male"
        assert legacy_switch.json()["protagonist"] == "Leon"
        assert legacy_switch.json()["practice_partner"] == "Emma"

        saved = client.get("/api/profile/me")
        assert saved.json()["gender"] == "male"
        assert saved.json()["protagonist"] == "Leon"
        assert saved.json()["practice_partner"] == "Emma"
    finally:
        app.dependency_overrides.clear()
        engine.dispose()


def test_female_selection_maps_to_emma_protagonist_and_leon_practice_partner():
    engine = setup_database()
    client = client_for(engine)
    try:
        register_and_login(client, "female_learner")
        selected = client.patch("/api/profile/me", json={"gender": "female"})
        assert selected.status_code == 200
        assert selected.json()["protagonist"] == "Emma"
        assert selected.json()["practice_partner"] == "Leon"
    finally:
        app.dependency_overrides.clear()
        engine.dispose()


def test_profile_update_ignores_client_supplied_owner_id():
    engine = setup_database()
    with Session(engine) as db:
        second = User(username="second_user", password_hash="not-used")
        db.add(second)
        db.flush()
        db.add(LearnerProfile(user_id=second.id, display_name="Second"))
        db.commit()
        second_id = second.id

    client = client_for(engine)
    try:
        register_and_login(client, "first_user")
        response = client.patch("/api/profile/me", json={
            "user_id": second_id,
            "display_name": "Changed First",
        })
        assert response.status_code == 200
        assert response.json()["display_name"] == "Changed First"
        with Session(engine) as db:
            first_user = db.scalar(select(User).where(User.username == "first_user"))
            assert first_user is not None
            first_profile = db.scalar(select(LearnerProfile).where(LearnerProfile.user_id == first_user.id))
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
