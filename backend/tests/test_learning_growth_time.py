from __future__ import annotations

from fastapi.testclient import TestClient
from pathlib import Path

from app import learning, storage
from app.main import app
from app.security import hash_password


def _recorded_speech_token(monkeypatch, client, headers, scenario_id, task_id, transcript):
    from app import speech_service

    monkeypatch.setattr(
        speech_service, "transcribe_upload",
        lambda *args, **kwargs: {"transcript": transcript, "engine": "test-local"},
    )
    response = client.post(
        "/api/learning/speech/transcribe",
        files={"audio": ("speech.webm", b"fake-audio", "audio/webm")},
        data={"scenario_id": scenario_id, "task_id": task_id},
        headers=headers,
    )
    assert response.status_code == 200, response.text
    return response.json()["speech_evidence_token"]


def _client(monkeypatch, tmp_path, username="timelearner"):
    monkeypatch.setattr(storage, "_STORE_PATH", tmp_path / f"{username}.json")
    storage._write(storage._empty())
    learner = storage.save_user({
        "username": username,
        "password_hash": hash_password("TimePass123!"),
        "role": "learner",
        "is_active": True,
    })
    client = TestClient(app)
    response = client.post("/api/auth/login", json={
        "username": username, "password": "TimePass123!"
    })
    assert response.status_code == 200
    headers = {"Authorization": "Bearer " + response.json()["access_token"]}
    return client, headers, learner


def test_foreground_learning_session_and_growth_api_are_account_scoped(monkeypatch, tmp_path):
    client, headers, learner = _client(monkeypatch, tmp_path)
    diagnostic = client.post("/api/learning/time/sessions", json={"activity": "diagnostic"}, headers=headers)
    assert diagnostic.status_code == 200
    started = client.post("/api/learning/time/sessions", json={"activity": "lesson"}, headers=headers)
    assert started.status_code == 200
    session_id = started.json()["id"]
    assert started.json()["user_id"] == learner["id"]

    heartbeat = client.post(
        f"/api/learning/time/sessions/{session_id}/heartbeat",
        json={"active": False},
        headers=headers,
    )
    assert heartbeat.status_code == 200
    assert heartbeat.json()["is_active"] is False

    finished = client.post(f"/api/learning/time/sessions/{session_id}/finish", headers=headers)
    assert finished.status_code == 200
    assert finished.json()["duration_seconds"] >= 0

    growth = client.get("/api/learning/growth?timezone_offset_minutes=480", headers=headers)
    assert growth.status_code == 200
    body = growth.json()
    assert len(body["daily"]) == 14
    assert body["daily_goal_minutes"] == 60
    assert body["last_30_days_minutes"] >= 0
    assert body["previous_7_days_minutes"] >= 0
    assert "study_time_trend_zh" in body
    assert "前台学习" in body["note_zh"]

    other = storage.save_user({
        "username": "other-timelearner",
        "password_hash": hash_password("OtherTimePass123!"),
        "role": "learner",
        "is_active": True,
    })
    other_login = client.post("/api/auth/login", json={
        "username": "other-timelearner", "password": "OtherTimePass123!"
    })
    other_headers = {"Authorization": "Bearer " + other_login.json()["access_token"]}
    foreign = client.post(
        f"/api/learning/time/sessions/{session_id}/heartbeat",
        json={"active": True},
        headers=other_headers,
    )
    assert foreign.status_code == 404


def test_adaptive_plan_prioritises_due_vocabulary_and_uses_verified_evidence(monkeypatch, tmp_path):
    client, headers, learner = _client(monkeypatch, tmp_path, "planlearner")
    storage.save_diagnostic_result(learner["id"], {
        "estimated_level": "A1",
        "skill_breakdown": {"grammar": {"correct": 0, "total": 1}},
    })
    storage.append_vocabulary_lookup(learner["id"], "appointment", "I have an appointment.")
    storage.append_learning_evidence({
        "user_id": learner["id"], "scenario_id": "test", "task_id": "grammar-1",
        "answer": "wrong", "correct": False, "skill": "grammar",
        "modality": "written", "source": "focused_practice",
        "created_at": "2027-01-01T10:00:00+00:00",
    })
    plan = client.get("/api/learning/plan", headers=headers)
    assert plan.status_code == 200
    body = plan.json()
    assert body["review_due_count"] == 1
    assert body["daily_blocks"][0]["focus"] == "到期词汇回忆"
    assert body["daily_goal_minutes"] == 60
    assert sum(block["minutes"] for block in body["daily_blocks"]) == 60
    assert body["focus_skill"] == "grammar"


def test_daily_plan_recommends_only_remaining_minutes_after_real_study_time():
    from app.learning_plan import build_plan

    plan = build_plan(
        {"estimated_level": "A1", "skill_breakdown": {"speaking": {"correct": 1, "total": 2}}},
        [],
        goal_minutes=60,
        review_due_count=3,
        study_minutes_today=45,
    )
    assert plan["daily_goal_minutes"] == 60
    assert plan["study_minutes_today"] == 45
    assert plan["remaining_minutes_today"] == 15
    assert plan["planned_minutes_today"] == 15
    assert sum(block["minutes"] for block in plan["daily_blocks"]) == 15


def test_scenario_recommendation_follows_verified_learning_priority():
    from app.learning_plan import choose_scenario

    scenarios = [
        {"id": "cafe", "skills": ["speaking", "listening"]},
        {"id": "library", "skills": ["reading", "writing"]},
    ]
    plan = {
        "focus_skill": "writing",
        "priority_skills": [{"skill": "writing"}, {"skill": "speaking"}],
    }
    assert choose_scenario(scenarios, plan, []) == "library"
    assert choose_scenario(scenarios, {"focus_skill": "speaking", "priority_skills": []}, []) == "cafe"


def test_story_extensions_include_venus_and_clara_with_aligned_tasks():
    for scenario_id, expected in (
        ("cambridge-classroom-01", {"venus", "clara"}),
        ("cambridge-campus-01", {"venus", "clara"}),
    ):
        scenario = learning.find_scenario(scenario_id)
        assert scenario is not None
        assert len(scenario["tasks"]) == len(scenario["dialogues"])
        assert len({task["id"] for task in scenario["tasks"]}) == len(scenario["tasks"])
        speakers = {line["speaker"] for turn in scenario["dialogues"] for line in turn}
        assert expected.issubset(speakers)
        assert all(line.get("text") and line.get("translation_zh") for turn in scenario["dialogues"] for line in turn)


def test_four_character_local_voice_profiles_are_distinct_and_british():
    from app import local_tts

    assert set(local_tts.VOICE_PROFILES) == {"leon", "emma", "venus", "clara"}
    voices = {profile["voice"] for profile in local_tts.VOICE_PROFILES.values()}
    assert len(voices) == 4
    assert all(profile["lang"] == "en-gb" for profile in local_tts.VOICE_PROFILES.values())
    assert local_tts.speed_factor_for_level("A1") < local_tts.speed_factor_for_level("B1")
    assert local_tts.speed_factor_for_level("B1") < local_tts.speed_factor_for_level("C1")


def test_character_speech_api_streams_local_audio_and_reports_engine_status(monkeypatch, tmp_path):
    from app import local_tts

    client, headers, _ = _client(monkeypatch, tmp_path, "voicelearner")
    status = client.get("/api/learning/speech/engine", headers=headers)
    assert status.status_code == 200
    assert status.json()["local_only"] is True
    assert set(status.json()["characters"]) == {"leon", "emma", "venus", "clara"}

    captured = {}
    monkeypatch.setattr(local_tts, "synthesize_wav", lambda text, character, speed_factor=0.88: captured.update({"speed_factor": speed_factor}) or b"RIFF-local-test")
    response = client.post(
        "/api/learning/speech/synthesize",
        json={"text": "Hello there.", "character": "venus", "pace": 0.88},
        headers=headers,
    )
    assert response.status_code == 200
    assert response.headers["content-type"] == "audio/wav"
    assert response.headers["x-ej-voice-engine"] == "kokoro-local"
    assert response.content == b"RIFF-local-test"
    assert captured["speed_factor"] == 0.88


def test_new_foreground_session_closes_previous_tab_session(monkeypatch, tmp_path):
    client, headers, _ = _client(monkeypatch, tmp_path, "multitablearner")
    first = client.post("/api/learning/time/sessions", json={"activity": "lesson"}, headers=headers)
    second = client.post("/api/learning/time/sessions", json={"activity": "practice"}, headers=headers)
    assert first.status_code == 200 and second.status_code == 200

    stale = client.post(
        f"/api/learning/time/sessions/{first.json()['id']}/heartbeat",
        json={"active": True},
        headers=headers,
    )
    assert stale.status_code == 404
    current = client.post(
        f"/api/learning/time/sessions/{second.json()['id']}/heartbeat",
        json={"active": True},
        headers=headers,
    )
    assert current.status_code == 200


def test_goal_completion_takes_priority_over_optional_due_reviews():
    from app.learning_plan import build_plan

    plan = build_plan(
        {"estimated_level": "A1", "skill_breakdown": {}},
        [],
        goal_minutes=60,
        review_due_count=8,
        study_minutes_today=60,
    )
    assert plan["remaining_minutes_today"] == 0
    assert plan["daily_blocks"] == []
    assert plan["focus_skill"] != "vocabulary"
    assert "目标已完成" in plan["next_step_zh"]
    assert "不会再给你安排额外的必做时长" in plan["explanation_zh"]


def test_study_time_heartbeat_preserves_fractional_seconds(monkeypatch, tmp_path):
    from datetime import datetime, timedelta, timezone

    client, headers, learner = _client(monkeypatch, tmp_path, "fractional-time")
    session = storage.start_study_session(learner["id"], "lesson")
    data = storage._read()
    entry = next(item for item in data["study_sessions"] if item["id"] == session["id"])
    entry["last_heartbeat_at"] = (datetime.now(timezone.utc) - timedelta(seconds=15.25)).isoformat()
    storage._write(data)

    result = storage.heartbeat_study_session(learner["id"], session["id"], active=True)
    assert result is not None
    assert isinstance(result["duration_seconds"], float)
    assert 15.0 < result["duration_seconds"] < 16.0


def test_skill_growth_requires_three_attempts_and_consecutive_weeks(monkeypatch, tmp_path):
    from datetime import datetime, timedelta, timezone

    client, headers, learner = _client(monkeypatch, tmp_path, "weekly-evidence")
    today = datetime.now(timezone.utc).date()
    current_week = today - timedelta(days=today.weekday())
    previous_week = current_week - timedelta(days=7)
    for index, correct in enumerate([True, True, False]):
        storage.append_learning_evidence({
            "user_id": learner["id"], "scenario_id": "focused-writing",
            "task_id": f"previous-{index}", "answer": "example",
            "correct": correct, "skill": "writing", "modality": "written",
            "created_at": datetime.combine(previous_week + timedelta(days=1), datetime.min.time(), tzinfo=timezone.utc).isoformat(),
        })
    for index, correct in enumerate([False, False, True]):
        storage.append_learning_evidence({
            "user_id": learner["id"], "scenario_id": "focused-writing",
            "task_id": f"current-{index}", "answer": "example",
            "correct": correct, "skill": "writing", "modality": "written",
            "created_at": datetime.combine(today, datetime.min.time(), tzinfo=timezone.utc).isoformat(),
        })
    response = client.get("/api/learning/growth", headers=headers)
    assert response.status_code == 200
    trend = next(item for item in response.json()["skill_trends"] if item["skill"] == "writing")
    assert len(trend["points"]) == 2
    assert trend["points"][0]["attempts"] == 3
    assert trend["points"][1]["attempts"] == 3
    assert trend["change_percentage_points"] < 0
    assert trend["trend_zh"] == "需要巩固"


def test_skill_growth_does_not_compare_non_consecutive_weeks(monkeypatch, tmp_path):
    from datetime import datetime, timedelta, timezone

    client, headers, learner = _client(monkeypatch, tmp_path, "weekly-gap")
    today = datetime.now(timezone.utc).date()
    current_week = today - timedelta(days=today.weekday())
    old_week = current_week - timedelta(days=14)
    for week, prefix in ((old_week, "old"), (current_week, "current")):
        for index, correct in enumerate([True, True, False]):
            storage.append_learning_evidence({
                "user_id": learner["id"], "scenario_id": "focused-writing",
                "task_id": f"{prefix}-{index}", "answer": "example",
                "correct": correct, "skill": "writing", "modality": "written",
                "created_at": datetime.combine(today if prefix == "current" else week + timedelta(days=1), datetime.min.time(), tzinfo=timezone.utc).isoformat(),
            })
    response = client.get("/api/learning/growth", headers=headers)
    assert response.status_code == 200
    trend = next(item for item in response.json()["skill_trends"] if item["skill"] == "writing")
    assert len(trend["points"]) == 2
    assert trend["change_percentage_points"] is None
    assert trend["trend_zh"] == "证据不足，继续观察"


def test_adaptive_plan_does_not_assign_another_full_hour_after_goal_is_met():
    from app import learning_plan

    plan = learning_plan.build_plan(
        {"estimated_level": "A1", "skill_breakdown": {}},
        [],
        goal_minutes=60,
        study_minutes_today=60,
    )
    assert plan["remaining_minutes_today"] == 0
    assert plan["daily_blocks"] == []
    assert plan["planned_minutes_today"] == 0
    assert "目标已完成" in plan["next_step_zh"]


def test_short_remaining_plan_has_no_zero_minute_blocks():
    from app.learning_plan import build_plan

    for studied, expected_remaining in ((59, 1), (58, 2), (57, 3)):
        plan = build_plan(
            {"estimated_level": "A1", "skill_breakdown": {}},
            [],
            goal_minutes=60,
            study_minutes_today=studied,
        )
        assert plan["remaining_minutes_today"] == expected_remaining
        assert sum(block["minutes"] for block in plan["daily_blocks"]) == expected_remaining
        assert all(block["minutes"] > 0 for block in plan["daily_blocks"])


def test_remaining_goal_rounds_up_until_the_target_is_really_reached():
    from app import learning_plan

    plan = learning_plan.build_plan(
        {"estimated_level": "A1", "skill_breakdown": {}},
        [],
        goal_minutes=60,
        study_minutes_today=59.5,
    )
    assert plan["remaining_minutes_today"] == 1
    assert plan["planned_minutes_today"] == 1


def test_learning_plan_api_passes_fractional_session_time_to_plan_builder(monkeypatch, tmp_path):
    from datetime import datetime, timezone
    from app import main

    client, headers, learner = _client(monkeypatch, tmp_path, "fractional-plan-api")
    session = storage.start_study_session(learner["id"], "lesson")
    data = storage._read()
    entry = next(item for item in data["study_sessions"] if item["id"] == session["id"])
    entry["started_at"] = datetime.now(timezone.utc).isoformat()
    entry["duration_seconds"] = 62.75
    entry["is_active"] = False
    entry["ended_at"] = datetime.now(timezone.utc).isoformat()
    storage._write(data)

    captured = {}

    def capture_plan(*args, **kwargs):
        captured["study_minutes_today"] = kwargs["study_minutes_today"]
        return {"study_minutes_today": kwargs["study_minutes_today"]}

    monkeypatch.setattr(main.learning_plan, "build_plan", capture_plan)
    response = client.get("/api/learning/plan?timezone_offset_minutes=0", headers=headers)

    assert response.status_code == 200
    assert captured["study_minutes_today"] == 62.75 / 60


def test_plan_requires_diagnostic_before_showing_adaptive_blocks():
    from app.learning_plan import build_plan

    plan = build_plan(
        None,
        [],
        goal_minutes=60,
        review_due_count=6,
        study_minutes_today=0,
    )
    assert plan["has_diagnostic"] is False
    assert plan["daily_blocks"] == []
    assert plan["planned_minutes_today"] == 0
    assert plan["next_step_zh"] == "完成起点诊断"


def test_daily_goal_uses_unrounded_time_for_completion_boundary():
    from app.learning_plan import build_plan

    almost = build_plan(
        {"estimated_level": "A1", "skill_breakdown": {}},
        [],
        goal_minutes=60,
        study_minutes_today=59.99,
    )
    complete = build_plan(
        {"estimated_level": "A1", "skill_breakdown": {}},
        [],
        goal_minutes=60,
        study_minutes_today=60.0,
    )
    assert almost["remaining_minutes_today"] == 1
    assert almost["study_minutes_today"] == 59.9
    assert complete["remaining_minutes_today"] == 0
    assert complete["daily_blocks"] == []


def test_verified_scenario_submission_updates_the_adaptive_plan(monkeypatch, tmp_path):
    client, headers, learner = _client(monkeypatch, tmp_path, "plan-evidence-loop")
    storage.save_diagnostic_result(learner["id"], {
        "estimated_level": "A1",
        "skill_breakdown": {},
    })

    token = _recorded_speech_token(
        monkeypatch, client, headers, "cambridge-library-01", "library-01-find",
        "Where can I find the history books?",
    )
    submitted = client.post(
        "/api/learning/scenarios/cambridge-library-01/tasks/library-01-find/submit",
        json={
            "answer": "Where can I find the history books?",
            "speech_evidence_token": token,
            "submission_id": "recorded-scene-000001",
        },
        headers=headers,
    )
    assert submitted.status_code == 200
    assert submitted.json()["correct"] is True
    assert submitted.json().get("evidence_id")

    refreshed_plan = client.get("/api/learning/plan?timezone_offset_minutes=0", headers=headers)
    assert refreshed_plan.status_code == 200
    plan = refreshed_plan.json()
    speaking = next(item for item in plan["priority_skills"] if item["skill"] == "speaking")
    assert speaking["evidence_count"] == 1
    assert plan["observed_attempts"] == 1

    uncertain = client.post(
        "/api/learning/scenarios/cambridge-library-01/tasks/library-01-find/submit",
        json={"answer": "I want a cup of coffee", "submission_id": "uncertain-scene-0001"},
        headers=headers,
    )
    assert uncertain.status_code == 422
    assert "录音" in uncertain.json()["detail"]

    after_uncertain = client.get("/api/learning/plan?timezone_offset_minutes=0", headers=headers)
    assert after_uncertain.status_code == 200
    assert after_uncertain.json()["observed_attempts"] == 1


def test_adaptive_plan_uses_only_reliable_pronunciation_scores():
    from app.learning_plan import build_plan

    plan = build_plan(
        {"estimated_level": "A1", "skill_breakdown": {}},
        [
            {
                "skill": "pronunciation",
                "correct": True,
                "pronunciation": {"reliable": False, "score": 10},
            },
            {
                "skill": "pronunciation",
                "correct": True,
                "pronunciation": {"reliable": True, "score": 82},
            },
        ],
    )
    pronunciation = next(
        item for item in plan["priority_skills"] if item["skill"] == "pronunciation"
    )
    assert pronunciation["evidence_count"] == 1
    assert pronunciation["estimated_accuracy"] == 82
    assert plan["observed_attempts"] == 1


def test_due_vocabulary_reviews_do_not_replace_the_observed_weak_skill_focus():
    from app.learning_plan import build_plan

    plan = build_plan(
        {"estimated_level": "A1", "skill_breakdown": {"grammar": {"correct": 0, "total": 2}}},
        [],
        goal_minutes=60,
        review_due_count=8,
    )
    assert plan["focus_skill"] == "grammar"
    assert plan["focus_skill_zh"] == "语法"
    assert plan["daily_blocks"][0] == {
        "minutes": 15,
        "focus": "到期词汇回忆",
        "skills": ["vocabulary"],
    }
    assert sum(block["minutes"] for block in plan["daily_blocks"]) == 60


def test_daily_time_allocation_shifts_between_oral_and_written_weakness():
    from app.learning_plan import build_plan

    speaking_focus = build_plan(
        {"estimated_level": "A1", "skill_breakdown": {
            "speaking": {"correct": 0, "total": 2},
            "writing": {"correct": 2, "total": 2},
        }},
        [],
        goal_minutes=60,
    )
    writing_focus = build_plan(
        {"estimated_level": "A1", "skill_breakdown": {
            "speaking": {"correct": 2, "total": 2},
            "writing": {"correct": 0, "total": 2},
        }},
        [],
        goal_minutes=60,
    )

    assert speaking_focus["focus_skill"] == "speaking"
    assert [block["minutes"] for block in speaking_focus["daily_blocks"]] == [27, 15, 12, 6]
    assert writing_focus["focus_skill"] == "writing"
    assert [block["minutes"] for block in writing_focus["daily_blocks"]] == [21, 18, 6, 15]
    assert speaking_focus["planned_minutes_today"] == writing_focus["planned_minutes_today"] == 60


def test_core_learning_loop_connects_focused_practice_to_new_scene_and_back_to_plan(monkeypatch, tmp_path):
    from app import learning

    client, headers, learner = _client(monkeypatch, tmp_path, "complete-learning-loop")
    storage.save_diagnostic_result(learner["id"], {
        "estimated_level": "A1",
        "skill_breakdown": {"grammar": {"correct": 0, "total": 2}},
    })

    focused = client.post(
        "/api/learning/practice/grammar/submit",
        json={"item_id": "grammar-a1-01", "answer": "is", "submission_id": "grammar-practice-0001"},
        headers=headers,
    )
    assert focused.status_code == 200, focused.text
    assert focused.json()["correct"] is True
    assert focused.json().get("evidence_id") is not None
    assert focused.json()["mastery"]["practice_attempts"] == 1

    plan_after_practice = client.get("/api/learning/plan?timezone_offset_minutes=0", headers=headers)
    assert plan_after_practice.status_code == 200
    assert plan_after_practice.json()["observed_attempts"] == 1
    assert plan_after_practice.json()["focus_skill"] == "grammar"

    next_scene_response = client.get(
        "/api/learning/scenarios/today?exclude_scenario_id=cambridge-cafe-01",
        headers=headers,
    )
    assert next_scene_response.status_code == 200
    next_scene = next_scene_response.json()
    assert next_scene["id"] != "cambridge-cafe-01"
    assert next_scene["tasks"]
    assert len(next_scene["tasks"]) == len(next_scene["dialogues"])

    source = learning.find_scenario(next_scene["id"])
    first_task = source["tasks"][0]
    answer = (
        first_task["accepted_answers"][0]
        if first_task["kind"] in {"spoken_response", "short_text"}
        else first_task["answer"]
    )
    migrated_payload = {"answer": answer, "submission_id": "migrated-scene-0001"}
    if first_task["kind"] == "spoken_response":
        migrated_payload["speech_evidence_token"] = _recorded_speech_token(
            monkeypatch, client, headers, next_scene["id"], first_task["id"], answer,
        )
    migrated = client.post(
        f"/api/learning/scenarios/{next_scene['id']}/tasks/{first_task['id']}/submit",
        json=migrated_payload,
        headers=headers,
    )
    assert migrated.status_code == 200, migrated.text
    assert migrated.json()["correct"] is True
    assert migrated.json().get("evidence_id") is not None

    final_plan = client.get("/api/learning/plan?timezone_offset_minutes=0", headers=headers)
    assert final_plan.status_code == 200
    assert final_plan.json()["observed_attempts"] == 2
    grammar = next(item for item in final_plan.json()["priority_skills"] if item["skill"] == "grammar")
    assert grammar["evidence_count"] >= 1



def test_spoken_scene_only_counts_real_recordings_as_speaking_evidence(monkeypatch, tmp_path):
    client, headers, learner = _client(monkeypatch, tmp_path, "spoken-modality")
    storage.save_diagnostic_result(learner["id"], {
        "estimated_level": "A1",
        "skill_breakdown": {},
    })

    manual = client.post(
        "/api/learning/scenarios/cambridge-library-01/tasks/library-01-find/submit",
        # A caller-supplied modality is not accepted as proof of a recording.
        json={"answer": "Where can I find the history books?", "modality": "spoken", "submission_id": "manual-scene-000001"},
        headers=headers,
    )
    assert manual.status_code == 422
    assert "录音" in manual.json()["detail"]
    assert storage.list_learning_evidence(learner["id"]) == []

    plan_after_manual = client.get("/api/learning/plan?timezone_offset_minutes=0", headers=headers).json()
    assert plan_after_manual["observed_attempts"] == 0
    assert not any(item["skill"] == "speaking" for item in plan_after_manual["priority_skills"])

    from app import speech_service
    monkeypatch.setattr(
        speech_service, "transcribe_upload",
        lambda *args, **kwargs: {
            "transcript": "Where can I find the history books?",
            "engine": "test-local",
        },
    )
    transcribed = client.post(
        "/api/learning/speech/transcribe",
        files={"audio": ("speech.webm", b"fake-audio", "audio/webm")},
        data={"scenario_id": "cambridge-library-01", "task_id": "library-01-find"},
        headers=headers,
    )
    assert transcribed.status_code == 200
    token = transcribed.json()["speech_evidence_token"]
    raw_store = Path(storage.store_path()).read_text(encoding="utf-8")
    assert token not in raw_store
    assert '"token_hash"' in raw_store

    wrong_task = client.post(
        "/api/learning/scenarios/cambridge-library-01/tasks/library-06-renew/submit",
        json={"answer": "Where can I find the history books?", "speech_evidence_token": token, "submission_id": "wrong-task-000001"},
        headers=headers,
    )
    assert wrong_task.status_code == 422

    other = storage.save_user({
        "username": "other-spoken-user",
        "password_hash": hash_password("TimePass123!"),
        "role": "learner",
        "is_active": True,
    })
    other_login = client.post("/api/auth/login", json={
        "username": "other-spoken-user", "password": "TimePass123!"
    })
    other_headers = {"Authorization": "Bearer " + other_login.json()["access_token"]}
    cross_account = client.post(
        "/api/learning/scenarios/cambridge-library-01/tasks/library-01-find/submit",
        json={"answer": "Where can I find the history books?", "speech_evidence_token": token, "submission_id": "cross-account-00001"},
        headers=other_headers,
    )
    assert cross_account.status_code == 422

    recorded = client.post(
        "/api/learning/scenarios/cambridge-library-01/tasks/library-01-find/submit",
        json={
            "answer": "Where can I find the history books?",
            "speech_evidence_token": token,
            "submission_id": "recorded-scene-submission-0001",
        },
        headers=headers,
    )
    assert recorded.status_code == 200
    assert recorded.json()["correct"] is True
    raw_store_after_submit = Path(storage.store_path()).read_text(encoding="utf-8")
    assert token not in raw_store_after_submit
    assert "speech_evidence_token_hash" in raw_store_after_submit
    evidence = storage.list_learning_evidence(learner["id"])
    assert evidence[0]["modality"] == "spoken"

    plan_after_recording = client.get("/api/learning/plan?timezone_offset_minutes=0", headers=headers).json()
    speaking = next(item for item in plan_after_recording["priority_skills"] if item["skill"] == "speaking")
    assert speaking["evidence_count"] == 1
    assert plan_after_recording["observed_attempts"] == 1

    invalid = client.post(
        "/api/learning/scenarios/cambridge-library-01/tasks/library-01-find/submit",
        json={
            "answer": "Where can I find the history books?",
            "speech_evidence_token": "invalid-recording-token-that-is-long-enough",
            "submission_id": "invalid-token-000001",
        },
        headers=headers,
    )
    assert invalid.status_code == 422

    replay = client.post(
        "/api/learning/scenarios/cambridge-library-01/tasks/library-01-find/submit",
        json={
            "answer": "Where can I find the history books?",
            "speech_evidence_token": token,
            "submission_id": "recorded-scene-submission-0001",
        },
        headers=headers,
    )
    assert replay.status_code == 200
    assert replay.json()["duplicate_submission"] is True
    assert replay.json()["evidence_id"] == recorded.json()["evidence_id"]
    assert len(storage.list_learning_evidence(learner["id"])) == 1


def test_written_scene_submission_id_prevents_duplicate_evidence_and_rejects_reuse(monkeypatch, tmp_path):
    client, headers, learner = _client(monkeypatch, tmp_path, "idempotent-scene")
    endpoint = "/api/learning/scenarios/cambridge-library-01/tasks/library-05-writing/submit"
    submission_id = "lesson-submit-0001"
    first_answer = "I'd like to borrow this book, please."
    payload = {"answer": first_answer, "submission_id": submission_id}
    first = client.post(endpoint, json=payload, headers=headers)
    assert first.status_code == 200
    replay = client.post(endpoint, json=payload, headers=headers)
    assert replay.status_code == 200
    assert replay.json()["duplicate_submission"] is True
    assert replay.json()["evidence_id"] == first.json()["evidence_id"]
    assert len(storage.list_learning_evidence(learner["id"])) == 1

    reused = client.post(endpoint, json={
        "answer": "I would like to borrow this book, please.",
        "submission_id": submission_id,
    }, headers=headers)
    assert reused.status_code == 422
    assert len(storage.list_learning_evidence(learner["id"])) == 1


def test_focused_speaking_text_fallback_is_not_counted_as_speaking_evidence(monkeypatch, tmp_path):
    client, headers, learner = _client(monkeypatch, tmp_path, "focused-spoken-modality")
    response = client.post(
        "/api/learning/practice/speaking/submit",
        json={"item_id": "speak-a1-01", "answer": "Hello, Emma.", "submission_id": "spoken-text-000001"},
        headers=headers,
    )
    assert response.status_code == 422
    assert storage.list_learning_evidence(learner["id"]) == []


def test_initial_diagnostic_accepts_natural_equivalent_coffee_orders():
    from app import diagnostic

    answers = {
        "vocab-01": "a",
        "grammar-01": "b",
        "meaning-01": "a",
        "grammar-02": "b",
        "vocab-02": "b",
        "reading-02": "a",
        "grammar-03": "b",
        "meaning-02": "a",
        "writing-01": "Can I have a hot coffee, please?",
    }
    result = diagnostic.evaluate(answers)
    assert result["skill_breakdown"]["writing"] == {"correct": 1, "total": 1}
    assert result["assessed_skills"] == ["vocabulary", "grammar", "reading", "writing"]
    assert result["pending_skills"] == ["listening", "speaking", "pronunciation"]
    assert all(result["skill_breakdown"][skill]["total"] == 0 for skill in result["pending_skills"])
    assert "尚未在本轮独立测评" in result["note_zh"]




def test_diagnostic_api_persists_seven_skill_coverage_into_adaptive_plan(monkeypatch, tmp_path):
    client, headers, learner = _client(monkeypatch, tmp_path, "diagnostic-seven-skills")
    assessment = client.get("/api/learning/diagnostic", headers=headers)
    assert assessment.status_code == 200
    assert {item["skill"] for item in assessment.json()["questions"]} == {
        "vocabulary", "grammar", "reading", "writing",
    }

    answers = {
        "vocab-01": "a",
        "grammar-01": "b",
        "meaning-01": "a",
        "grammar-02": "b",
        "vocab-02": "b",
        "reading-02": "a",
        "grammar-03": "b",
        "meaning-02": "a",
        "writing-01": "Can I have a hot coffee, please?",
    }
    submitted = client.post("/api/learning/diagnostic/submit", json=answers, headers=headers)
    assert submitted.status_code == 200
    result = submitted.json()
    assert result["pending_skills"] == ["listening", "speaking", "pronunciation"]
    saved = storage.latest_diagnostic_result(learner["id"])
    assert saved["pending_skills"] == result["pending_skills"]

    plan = client.get("/api/learning/plan?timezone_offset_minutes=0", headers=headers)
    assert plan.status_code == 200
    mastery = {item["skill"]: item for item in plan.json()["skill_mastery"]}
    assert set(mastery) == {
        "vocabulary", "grammar", "listening", "speaking", "reading", "writing", "pronunciation",
    }
    assert mastery["pronunciation"]["estimated_level"] == "待语音评估"
    assert "等待这项能力的独立证据" in mastery["speaking"]["status_zh"]

def test_pronunciation_growth_uses_only_reliable_numeric_scores(monkeypatch, tmp_path):
    from datetime import datetime, timedelta, timezone

    client, headers, learner = _client(monkeypatch, tmp_path, "pronunciation-weekly")
    today = datetime.now(timezone.utc).date()
    current_week = today - timedelta(days=today.weekday())
    previous_week = current_week - timedelta(days=7)
    for week, scores, prefix in (
        (previous_week, [60, 70, 80], "previous"),
        (current_week, [80, 90, 100], "current"),
    ):
        event_day = today if prefix == "current" else week + timedelta(days=1)
        for index, score in enumerate(scores):
            storage.append_learning_evidence({
                "user_id": learner["id"], "scenario_id": "focused-pronunciation",
                "task_id": f"{prefix}-{index}", "answer": "hello",
                "correct": True, "skill": "pronunciation", "modality": "spoken",
                "pronunciation": {"reliable": True, "score": score, "issues": []},
                "created_at": datetime.combine(week + timedelta(days=1), datetime.min.time(), tzinfo=timezone.utc).isoformat(),
            })
    storage.append_learning_evidence({
        "user_id": learner["id"], "scenario_id": "focused-pronunciation",
        "task_id": "unreliable", "answer": "hello",
        "correct": True, "skill": "pronunciation", "modality": "spoken",
        "pronunciation": {"reliable": True, "issues": [{"expected_phone": "h"}]},
        "created_at": datetime.combine(current_week + timedelta(days=1), datetime.min.time(), tzinfo=timezone.utc).isoformat(),
    })
    response = client.get("/api/learning/growth", headers=headers)
    assert response.status_code == 200
    trend = next(item for item in response.json()["skill_trends"] if item["skill"] == "pronunciation")
    assert [point["accuracy"] for point in trend["points"]] == [70, 90]
    assert [point["attempts"] for point in trend["points"]] == [3, 3]
    assert trend["change_percentage_points"] == 20


def test_storage_migrates_legacy_plaintext_speech_tokens_to_hashes(tmp_path, monkeypatch):
    import hashlib
    import json
    from datetime import datetime, timedelta, timezone

    legacy_used = "legacy-used-recording-proof"
    legacy_pending = "legacy-pending-recording-proof"
    store_path = tmp_path / "legacy-users.json"
    store_path.write_text(json.dumps({
        "next_user_id": 2,
        "users": [{
            "id": 1, "username": "legacy-learner", "role": "learner",
            "is_active": True, "password_hash": "test-only",
        }],
        "sessions": [],
        "learning_evidence": [{
            "id": 1, "user_id": 1, "scenario_id": "cambridge-library-01",
            "task_id": "library-01-find", "answer": "Where is the library?",
            "skill": "speaking", "modality": "spoken",
            "speech_evidence_token": legacy_used,
        }],
        "speech_evidence_tokens": [{
            "token": legacy_pending, "user_id": 1,
            "transcript": "where is the library?",
            "scenario_id": "cambridge-library-01", "task_id": "library-01-find",
            "expires_at": (datetime.now(timezone.utc) + timedelta(minutes=5)).isoformat(),
        }],
    }), encoding="utf-8")
    monkeypatch.setattr(storage, "_STORE_PATH", store_path)

    assert storage.health_owner_initialized() is False
    migrated = store_path.read_text(encoding="utf-8")
    body = json.loads(migrated)
    assert legacy_used not in migrated
    assert legacy_pending not in migrated
    assert body["learning_evidence"][0]["speech_evidence_token_hash"] == hashlib.sha256(legacy_used.encode()).hexdigest()
    assert body["speech_evidence_tokens"][0]["token_hash"] == hashlib.sha256(legacy_pending.encode()).hexdigest()
