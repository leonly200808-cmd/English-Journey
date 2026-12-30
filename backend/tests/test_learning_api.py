from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool
from fastapi.testclient import TestClient

from app.db.base import Base
from app.db.session import get_db
from app.main import app


def setup_database():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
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
        "username": username,
        "password": "a-strong-password",
    })
    assert registered.status_code == 201
    logged_in = client.post("/api/auth/login", json={
        "username": username,
        "password": "a-strong-password",
    })
    assert logged_in.status_code == 200


def test_word_lookup_is_recorded_and_repeated_lookups_increment_count():
    engine = setup_database()
    client = client_for(engine)
    try:
        register_and_login(client, "word_learner")
        first = client.post("/api/learning/words/lookup", json={
            "word": "available",
            "phonetic": "/əˈveɪləbl/",
            "meaning_zh": "有空的；可用的",
            "context": "Is this seat available?",
        })
        assert first.status_code == 200
        assert first.json()["lookup_count"] == 1
        assert first.json()["latest_context"] == "Is this seat available?"

        second = client.post("/api/learning/words/lookup", json={
            "word": "AVAILABLE",
            "context": "Is the room available?",
        })
        assert second.status_code == 200
        assert second.json()["lookup_count"] == 2
        assert second.json()["latest_context"] == "Is the room available?"

        overview = client.get("/api/learning/overview")
        assert overview.status_code == 200
        assert overview.json()["word_review_count"] == 1
        assert overview.json()["evidence_count"] == 2
    finally:
        app.dependency_overrides.clear()
        engine.dispose()


def test_looking_up_a_mastered_word_returns_it_to_the_review_queue():
    engine = setup_database()
    client = client_for(engine)
    try:
        register_and_login(client, "review_learner")
        first = client.post("/api/learning/words/lookup", json={"word": "available"})
        assert first.status_code == 200

        from sqlalchemy import select
        from app.models import WordReviewItem

        with Session(engine) as db:
            item = db.scalar(select(WordReviewItem).where(WordReviewItem.word == "available"))
            assert item is not None
            item.status = "mastered"
            item.next_review_at = None
            db.commit()

        looked_up_again = client.post("/api/learning/words/lookup", json={"word": "available"})
        assert looked_up_again.status_code == 200
        assert looked_up_again.json()["status"] == "reviewing"
        assert looked_up_again.json()["next_review_at"] is not None
    finally:
        app.dependency_overrides.clear()
        engine.dispose()


def test_learning_evidence_and_word_reviews_are_private_to_each_account():
    engine = setup_database()
    first_client = client_for(engine)
    try:
        register_and_login(first_client, "learner_alpha")
        created = first_client.post("/api/learning/evidence", json={
            "event_type": "task_attempt",
            "skill": "speaking",
            "scenario_key": "campus_cafe",
            "is_correct": True,
        })
        assert created.status_code == 201

        first_lookup = first_client.post("/api/learning/words/lookup", json={
            "word": "receipt",
            "context": "Could I have a receipt?",
        })
        assert first_lookup.status_code == 200

        second_client = client_for(engine)
        register_and_login(second_client, "learner_beta")
        second_overview = second_client.get("/api/learning/overview")
        assert second_overview.status_code == 200
        assert second_overview.json()["evidence_count"] == 0
        assert second_overview.json()["word_review_count"] == 0
        assert second_client.get("/api/learning/reviews").json() == []

        first_overview = first_client.get("/api/learning/overview")
        assert first_overview.json()["evidence_count"] == 2
        assert first_overview.json()["word_review_count"] == 1
    finally:
        app.dependency_overrides.clear()
        engine.dispose()


def test_learning_endpoints_require_authentication():
    engine = setup_database()
    client = client_for(engine)
    try:
        assert client.get("/api/learning/overview").status_code == 401
        assert client.post("/api/learning/evidence", json={
            "event_type": "task_attempt",
        }).status_code == 401
        assert client.post("/api/learning/words/lookup", json={
            "word": "hello",
        }).status_code == 401
    finally:
        app.dependency_overrides.clear()
        engine.dispose()
