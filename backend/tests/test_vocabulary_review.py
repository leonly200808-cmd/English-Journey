from __future__ import annotations

from datetime import datetime, timezone

from fastapi.testclient import TestClient

from app import storage
from app.main import app
from app.security import hash_password


def _isolated_learner_store(monkeypatch, tmp_path):
    monkeypatch.setattr(storage, "_STORE_PATH", tmp_path / "users.json")
    storage._write(storage._empty())
    learner = storage.save_user({
        "username": "reviewlearner",
        "password_hash": hash_password("ReviewPass123!"),
        "role": "learner",
        "is_active": True,
    })
    return learner


def test_vocabulary_review_uses_progressive_intervals_and_retry_reset(monkeypatch, tmp_path):
    learner = _isolated_learner_store(monkeypatch, tmp_path)
    storage.append_vocabulary_lookup(learner["id"], "appointment", "I have an appointment.")
    storage.append_vocabulary_lookup(learner["id"], "appointment", "The appointment is tomorrow.")

    first = storage.grade_vocabulary_review(learner["id"], "appointment", "remember")
    assert first["repetitions"] == 1
    assert first["interval_days"] == 1
    assert first["status"] == "reviewing"

    second = storage.grade_vocabulary_review(learner["id"], "appointment", "remember")
    assert second["repetitions"] == 2
    assert second["interval_days"] == 3

    third = storage.grade_vocabulary_review(learner["id"], "appointment", "remember")
    assert third["repetitions"] == 3
    assert third["interval_days"] == 7
    assert third["status"] == "stable"

    # Looking the word up again is fresh evidence that recall was not immediate.
    storage.append_vocabulary_lookup(learner["id"], "appointment", "I need to make an appointment.")
    looked_up_again = storage.list_vocabulary_review_states(learner["id"])[0]
    assert looked_up_again["repetitions"] == 0
    assert looked_up_again["interval_days"] == 0
    assert looked_up_again["status"] == "learning"

    retry = storage.grade_vocabulary_review(learner["id"], "appointment", "again")
    assert retry["repetitions"] == 0
    assert retry["interval_days"] == 0
    assert retry["status"] == "learning"
    due = datetime.fromisoformat(retry["due_at"])
    now = datetime.now(timezone.utc)
    assert 0 < (due - now).total_seconds() <= 10 * 60 + 2


def test_vocabulary_review_api_is_account_scoped_and_only_returns_due_words(monkeypatch, tmp_path):
    learner = _isolated_learner_store(monkeypatch, tmp_path)
    other = storage.save_user({
        "username": "otherreviewlearner",
        "password_hash": hash_password("OtherReviewPass123!"),
        "role": "learner",
        "is_active": True,
    })
    storage.append_vocabulary_lookup(learner["id"], "appointment", "I have an appointment.")
    storage.append_vocabulary_lookup(other["id"], "classroom", "The classroom is open.")

    with TestClient(app) as client:
        login = client.post("/api/auth/login", json={
            "username": "reviewlearner",
            "password": "ReviewPass123!",
        })
        assert login.status_code == 200
        headers = {"Authorization": "Bearer " + login.json()["access_token"]}

        queue = client.get("/api/learning/review", headers=headers)
        assert queue.status_code == 200
        body = queue.json()
        assert body["total_words"] == 1
        assert body["due_words"] == 1
        assert [item["word"] for item in body["items"]] == ["appointment"]

        graded = client.post(
            "/api/learning/review/appointment/grade",
            json={"rating": "remember"},
            headers=headers,
        )
        assert graded.status_code == 200
        assert graded.json()["interval_days"] == 1

        refreshed = client.get("/api/learning/review", headers=headers)
        assert refreshed.status_code == 200
        assert refreshed.json()["items"] == []
        assert refreshed.json()["total_words"] == 1

        missing = client.post(
            "/api/learning/review/classroom/grade",
            json={"rating": "remember"},
            headers=headers,
        )
        assert missing.status_code == 404
