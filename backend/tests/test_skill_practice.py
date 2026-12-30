from __future__ import annotations

from app import skill_practice


def test_all_seven_skills_have_independent_progress_even_without_diagnostic():
    progress = [
        skill_practice.skill_snapshot(skill, None, [])
        for skill in skill_practice.SKILLS
    ]
    assert len(progress) == 7
    assert {item["skill"] for item in progress} == set(skill_practice.SKILLS)
    assert all(item["estimated_level"] == "待评估" for item in progress)
    assert all(item["accuracy"] is None for item in progress)


def test_one_correct_answer_does_not_mark_skill_as_mastered():
    evidence = [{"skill": "grammar", "correct": True}]
    snapshot = skill_practice.skill_snapshot("grammar", None, evidence)
    assert snapshot["estimated_level"] == "待评估"
    assert snapshot["evidence_count"] == 1


def test_repeated_evidence_changes_only_the_relevant_skill():
    evidence = [
        {"skill": "grammar", "correct": True},
        {"skill": "grammar", "correct": True},
        {"skill": "grammar", "correct": True},
        {"skill": "vocabulary", "correct": False},
        {"skill": "vocabulary", "correct": False},
        {"skill": "vocabulary", "correct": False},
    ]
    grammar = skill_practice.skill_snapshot("grammar", None, evidence)
    vocabulary = skill_practice.skill_snapshot("vocabulary", None, evidence)
    assert grammar["estimated_level"] == "A2"
    assert vocabulary["estimated_level"] == "A1"


def test_practice_hides_answer_until_submission():
    snapshot = skill_practice.skill_snapshot("vocabulary", None, [])
    practice = skill_practice.build_practice("vocabulary", snapshot, [])
    assert practice["item"]["id"] == "vocab-cafe-01"
    assert "answer" not in practice["item"]
    assert "accepted" not in practice["item"]
    result = skill_practice.evaluate("vocabulary", "vocab-cafe-01", "coffee")
    assert result["correct"] is True
    assert result["correct_answer"] == "coffee"


def test_pronunciation_is_honest_about_current_scoring_limit():
    snapshot = skill_practice.skill_snapshot("pronunciation", None, [])
    practice = skill_practice.build_practice("pronunciation", snapshot, [])
    assert practice["item"]["kind"] == "repeat"
    assert "尚不对音素准确度打分" in practice["item"]["feedback_zh"]
    result = skill_practice.evaluate("pronunciation", practice["item"]["id"], "completed")
    assert result["correct"] is True


def test_focused_practice_api_records_evidence_and_returns_updated_mastery():
    from fastapi.testclient import TestClient
    from app.main import app
    from app import storage
    from app.security import hash_password

    if storage.find_user("focuslearner") is None:
        storage.save_user({
            "username": "focuslearner",
            "password_hash": hash_password("FocusPass123!"),
            "role": "learner",
            "is_active": True,
        })
    with TestClient(app) as client:
        login = client.post("/api/auth/login", json={
            "username": "focuslearner",
            "password": "FocusPass123!",
        })
        headers = {"Authorization": "Bearer " + login.json()["access_token"]}
        skills = client.get("/api/learning/skills", headers=headers)
        assert skills.status_code == 200
        assert len(skills.json()["skills"]) == 7

        practice = client.get("/api/learning/practice/vocabulary", headers=headers)
        assert practice.status_code == 200
        item = practice.json()["item"]
        assert "answer" not in item

        submitted = client.post(
            "/api/learning/practice/vocabulary/submit",
            json={"item_id": item["id"], "answer": "coffee"},
            headers=headers,
        )
        assert submitted.status_code == 200
        assert submitted.json()["correct"] is True
        assert submitted.json()["mastery"]["practice_attempts"] == 1
        assert submitted.json()["next_step_zh"].startswith("回到")
        plan = client.get("/api/learning/plan", headers=headers)
        assert len(plan.json()["skill_mastery"]) == 7



def test_post_practice_story_can_exclude_the_previous_scenario():
    from fastapi.testclient import TestClient
    from app.main import app
    from app import storage
    from app.security import hash_password

    if storage.find_user("storyreturn") is None:
        storage.save_user({
            "username": "storyreturn",
            "password_hash": hash_password("StoryPass123!"),
            "role": "learner",
            "is_active": True,
        })
    with TestClient(app) as client:
        login = client.post("/api/auth/login", json={
            "username": "storyreturn",
            "password": "StoryPass123!",
        })
        headers = {"Authorization": "Bearer " + login.json()["access_token"]}
        first = client.get("/api/learning/scenarios/today", headers=headers).json()
        assert first["id"] == "cambridge-cafe-01"
        next_story = client.get(
            "/api/learning/scenarios/today?exclude_scenario_id=cambridge-cafe-01",
            headers=headers,
        )
        assert next_story.status_code == 200
        assert next_story.json()["id"] != first["id"]
