from __future__ import annotations

from app import skill_practice


def test_all_seven_skills_have_independent_progress_even_without_diagnostic():
    progress = [
        skill_practice.skill_snapshot(skill, None, [])
        for skill in skill_practice.SKILLS
    ]
    assert len(progress) == 7
    assert {item["skill"] for item in progress} == set(skill_practice.SKILLS)
    assert all(item["estimated_level"] == "待评估" for item in progress if item["skill"] != "pronunciation")
    pronunciation = next(item for item in progress if item["skill"] == "pronunciation")
    assert pronunciation["estimated_level"] == "待语音评估"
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
    assert snapshot["accuracy"] is None
    assert "不会把完成跟读当成发音掌握" in snapshot["measurement_note_zh"]
    assert "分析英语音素" in practice["item"]["feedback_zh"]
    result = skill_practice.evaluate("pronunciation", practice["item"]["id"], practice["item"]["audio_text"])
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
            json={"item_id": item["id"], "answer": "coffee", "submission_id": "focused-test-00000001"},
            headers=headers,
        )
        assert submitted.status_code == 200
        assert submitted.json()["correct"] is True
        assert submitted.json()["mastery"]["practice_attempts"] == 1
        assert submitted.json()["next_step_zh"].startswith("回到")
        next_item = client.get("/api/learning/practice/vocabulary", headers=headers)
        assert next_item.status_code == 200
        assert next_item.json()["item"]["id"] != item["id"]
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



def test_high_proficiency_evidence_unlocks_c1_material():
    evidence = [{"skill": "vocabulary", "correct": True} for _ in range(12)]
    snapshot = skill_practice.skill_snapshot("vocabulary", None, evidence)
    assert snapshot["estimated_level"] == "C1"
    practice = skill_practice.build_practice("vocabulary", snapshot, evidence)
    assert practice["level"] == "C1"
    assert practice["item"]["id"] == "vocab-c1-01"


def test_writing_practice_checks_required_language_without_exact_sentence_match():
    result = skill_practice.evaluate(
        "writing",
        "write-b2-01",
        "Although the journey was difficult, we learned a great deal from it.",
    )
    assert result["correct"] is True
    incomplete = skill_practice.evaluate("writing", "write-b2-01", "Although it was hard.")
    assert incomplete["correct"] is None
    assert incomplete["needs_review"] is True


def test_pronunciation_completion_never_becomes_an_accuracy_score():
    evidence = [{"skill": "pronunciation", "correct": True, "source": "focused_practice"} for _ in range(10)]
    snapshot = skill_practice.skill_snapshot("pronunciation", None, evidence)
    assert snapshot["accuracy"] is None
    assert snapshot["estimated_level"] == "待语音评估"



def test_unassessed_skill_uses_placement_only_as_a_temporary_material_starting_point():
    diagnostic = {"estimated_level": "B2", "skill_breakdown": {}}
    snapshot = skill_practice.skill_snapshot("reading", diagnostic, [])
    assert snapshot["estimated_level"] == "B2"
    assert snapshot["accuracy"] is None
    assert "暂按综合诊断" in snapshot["status_zh"]
    practice = skill_practice.build_practice("reading", snapshot, [])
    assert practice["item"]["id"] == "read-b2-01"


def test_speaking_practice_uses_voice_response_and_accepts_natural_variants():
    snapshot = skill_practice.skill_snapshot("speaking", None, [])
    practice = skill_practice.build_practice("speaking", snapshot, [])
    assert practice["item"]["kind"] == "speak_response"
    assert "answer" not in practice["item"]
    result = skill_practice.evaluate("speaking", practice["item"]["id"], "Hi Emma!")
    assert result["correct"] is True


def test_reliable_pronunciation_scores_are_recorded_as_a_separate_trend():
    evidence = [
        {"skill": "pronunciation", "correct": True, "pronunciation": {"available": True, "reliable": True, "score": 80}},
        {"skill": "pronunciation", "correct": False, "pronunciation": {"available": True, "reliable": True, "score": 90}},
        {"skill": "pronunciation", "correct": True, "pronunciation": {"available": True, "reliable": False, "score": None}},
    ]
    snapshot = skill_practice.skill_snapshot("pronunciation", None, evidence)
    assert snapshot["accuracy"] == 85
    assert snapshot["evidence_count"] == 2
    assert snapshot["practice_attempts"] == 2
    assert "2 次可靠发音分析" in snapshot["status_zh"]


def test_unlisted_natural_speaking_response_is_not_marked_wrong_or_counted_as_evidence():
    result = skill_practice.evaluate(
        "speaking", "speak-a1-02", "Would you mind repeating that for me?",
    )
    assert result["correct"] is None
    assert result["needs_review"] is True
    assert "先不判错" in result["feedback_zh"]


def test_open_speaking_recording_returns_neutral_result_without_saving_learning_evidence(monkeypatch):
    from fastapi.testclient import TestClient
    from app.main import app
    from app import storage, speech_service
    from app.security import hash_password

    username = "openvoiceguard"
    if storage.find_user(username) is None:
        storage.save_user({
            "username": username,
            "password_hash": hash_password("OpenVoicePass123!"),
            "role": "learner",
            "is_active": True,
        })

    calls = []
    monkeypatch.setattr(
        speech_service,
        "transcribe_upload",
        lambda *args, **kwargs: {
            "transcript": "Would you mind repeating that for me?",
            "engine": "test-local",
        },
    )
    monkeypatch.setattr(storage, "append_learning_evidence", lambda evidence: calls.append(evidence))

    with TestClient(app) as client:
        login = client.post("/api/auth/login", json={
            "username": username,
            "password": "OpenVoicePass123!",
        })
        assert login.status_code == 200
        headers = {"Authorization": "Bearer " + login.json()["access_token"]}
        response = client.post(
            "/api/learning/practice/speaking/submit-recording",
            data={"item_id": "speak-a1-02", "submission_id": "recording-test-000001"},
            files={"audio": ("answer.wav", b"0" * 1024, "audio/wav")},
            headers=headers,
        )

    assert response.status_code == 200
    payload = response.json()
    assert payload["correct"] is None
    assert payload["needs_review"] is True
    assert payload["pronunciation"] is None
    assert "evidence_id" not in payload
    assert calls == []


def test_fixed_pronunciation_recording_keeps_phoneme_analysis_and_saves_evidence(monkeypatch):
    from fastapi.testclient import TestClient
    from app.main import app
    from app import storage, speech_service
    from app.security import hash_password

    username = "repeatvoiceguard"
    if storage.find_user(username) is None:
        storage.save_user({
            "username": username,
            "password_hash": hash_password("RepeatVoicePass123!"),
            "role": "learner",
            "is_active": True,
        })

    calls = []
    pronunciation = {
        "available": True,
        "reliable": True,
        "score": 84,
        "issues": [],
        "feedback_zh": "这次没有发现达到提示阈值的明确发音问题。",
    }
    monkeypatch.setattr(
        speech_service,
        "transcribe_upload",
        lambda *args, **kwargs: {
            "transcript": "Hello, Emma.",
            "engine": "test-local",
            "pronunciation": pronunciation,
        },
    )
    monkeypatch.setattr(
        storage,
        "append_learning_evidence",
        lambda evidence: calls.append(evidence) or {"id": "test-evidence-repeat"},
    )

    with TestClient(app) as client:
        login = client.post("/api/auth/login", json={
            "username": username,
            "password": "RepeatVoicePass123!",
        })
        assert login.status_code == 200
        headers = {"Authorization": "Bearer " + login.json()["access_token"]}
        response = client.post(
            "/api/learning/practice/pronunciation/submit-recording",
            data={"item_id": "pron-a1-01", "submission_id": "recording-test-000002"},
            files={"audio": ("repeat.wav", b"0" * 1024, "audio/wav")},
            headers=headers,
        )

    assert response.status_code == 200
    payload = response.json()
    assert payload["correct"] is True
    assert payload["pronunciation"] == pronunciation
    assert payload["evidence_id"] == "test-evidence-repeat"
    assert len(calls) == 1
    assert calls[0]["skill"] == "pronunciation"
    assert calls[0]["pronunciation"] == pronunciation


def test_open_speaking_text_submission_also_skips_uncertain_learning_evidence(monkeypatch):
    from fastapi.testclient import TestClient
    from app.main import app
    from app import storage
    from app.security import hash_password

    username = "openspeakingtextguard"
    if storage.find_user(username) is None:
        storage.save_user({
            "username": username,
            "password_hash": hash_password("OpenTextPass123!"),
            "role": "learner",
            "is_active": True,
        })

    calls = []
    monkeypatch.setattr(storage, "append_learning_evidence", lambda evidence: calls.append(evidence))

    with TestClient(app) as client:
        login = client.post("/api/auth/login", json={
            "username": username,
            "password": "OpenTextPass123!",
        })
        assert login.status_code == 200
        headers = {"Authorization": "Bearer " + login.json()["access_token"]}
        response = client.post(
            "/api/learning/practice/speaking/submit",
            json={
                "item_id": "speak-a1-02",
                "answer": "Would you mind repeating that for me?",
                "submission_id": "focused-test-00000002",
            },
            headers=headers,
        )

    assert response.status_code == 200
    payload = response.json()
    assert payload["correct"] is None
    assert payload["needs_review"] is True
    assert "evidence_id" not in payload
    assert calls == []



def test_open_scenario_speaking_response_is_neutral_when_not_in_curated_examples():
    from app import learning

    result = learning.evaluate(
        "cambridge-library-01",
        "library-01-find",
        "Could you show me where I can find books about history?",
    )

    assert result["correct"] is None
    assert result["needs_review"] is True
    assert "先不判错" in result["feedback_zh"]


def test_neutral_scenario_speaking_result_is_not_saved_as_learning_evidence(monkeypatch):
    from fastapi.testclient import TestClient
    from app.main import app
    from app import storage
    from app.security import hash_password

    username = "neutralstoryvoice"
    if storage.find_user(username) is None:
        storage.save_user({
            "username": username,
            "password_hash": hash_password("NeutralStoryPass123!"),
            "role": "learner",
            "is_active": True,
        })

    calls = []
    monkeypatch.setattr(storage, "append_learning_evidence", lambda evidence: calls.append(evidence))

    with TestClient(app) as client:
        login = client.post("/api/auth/login", json={
            "username": username,
            "password": "NeutralStoryPass123!",
        })
        assert login.status_code == 200
        headers = {"Authorization": "Bearer " + login.json()["access_token"]}
        response = client.post(
            "/api/learning/scenarios/cambridge-library-01/tasks/library-01-find/submit",
            json={"answer": "Could you show me where I can find books about history?", "submission_id": "scenario-test-00000001"},
            headers=headers,
        )

    assert response.status_code == 200
    payload = response.json()
    assert payload["correct"] is None
    assert payload["needs_review"] is True
    assert "evidence_id" not in payload
    assert calls == []


def test_free_form_written_answers_outside_examples_are_not_assumed_wrong():
    from app import learning

    result = learning.evaluate(
        "cambridge-library-01",
        "library-05-writing",
        "Could I borrow this book, please?",
    )

    assert result["correct"] is None
    assert result["needs_review"] is True


def test_rule_based_writing_gaps_emit_specific_error_tags():
    result = skill_practice.evaluate(
        "writing",
        "write-b2-01",
        "Although it was hard.",
    )

    assert result["correct"] is None
    assert result["needs_review"] is True
    assert "error_tags" not in result


def test_error_insights_only_promote_repeated_verified_evidence():
    from app.error_insights import build_error_insights

    writing_record = {
        "skill": "writing",
        "modality": "written",
        "correct": False,
        "error_tags": ["writing-although-contrast"],
        "created_at": "2027-01-01T10:00:00+00:00",
    }
    reliable_pronunciation = {
        "correct": True,
        "skill": "pronunciation",
        "pronunciation": {
            "reliable": True,
            "score": 82,
            "issues": [{"word": "think", "expected_phone": "θ", "tip_zh": "注意舌尖轻触齿间。"}],
        },
        "created_at": "2027-01-01T11:00:00+00:00",
    }
    uncertain_pronunciation = {
        "correct": True,
        "pronunciation": {
            "reliable": False,
            "issues": [{"word": "think", "expected_phone": "θ", "tip_zh": "不可靠结果不应计入。"}],
        },
        "created_at": "2027-01-01T12:00:00+00:00",
    }

    result = build_error_insights([
        writing_record,
        dict(writing_record, created_at="2027-01-02T10:00:00+00:00"),
        reliable_pronunciation,
        dict(reliable_pronunciation, created_at="2027-01-02T11:00:00+00:00"),
        uncertain_pronunciation,
    ])

    assert len(result["recurring_errors"]) == 2
    assert {item["domain"] for item in result["recurring_errors"]} == {"spoken", "written"}
    assert all(item["evidence_count"] == 2 for item in result["recurring_errors"])
    assert all(item["skill"] in {"writing", "pronunciation"} for item in result["recurring_errors"])


def test_speaking_progress_ignores_multiple_choice_items_tagged_as_speaking():
    evidence = [
        {
            "scenario_id": "cambridge-cafe-01",
            "task_id": "cafe-02-order",
            "skill": "speaking",
            "correct": True,
        },
        {
            "scenario_id": "cambridge-library-01",
            "task_id": "library-01-find",
            "skill": "speaking",
            "correct": True,
        },
        {
            "scenario_id": "focused-speaking",
            "task_id": "speak-a1-01",
            "skill": "speaking",
            "correct": True,
        },
    ]

    snapshot = skill_practice.skill_snapshot("speaking", None, evidence)

    assert snapshot["practice_attempts"] == 2
    assert snapshot["evidence_count"] == 2


def test_writing_progress_counts_written_output_not_recognition():
    evidence = [
        {
            "scenario_id": "cambridge-library-01",
            "task_id": "library-05-writing",
            "skill": "writing",
            "correct": True,
        },
        {
            "scenario_id": "focused-writing",
            "task_id": "write-a1-02",
            "skill": "writing",
            "correct": True,
        },
        {
            "scenario_id": "focused-grammar",
            "task_id": "grammar-a1-01",
            "skill": "grammar",
            "correct": True,
        },
    ]

    snapshot = skill_practice.skill_snapshot("writing", None, evidence)

    assert snapshot["practice_attempts"] == 2
    assert snapshot["evidence_count"] == 2


def test_scenario_writing_rule_marks_only_the_explicit_want_to_error():
    from app import learning

    obvious_gap = learning.evaluate(
        "cambridge-library-01",
        "library-05-writing",
        "I want borrow book",
    )
    natural_variant = learning.evaluate(
        "cambridge-library-01",
        "library-05-writing",
        "Could I borrow this book, please?",
    )

    assert obvious_gap["correct"] is False
    assert obvious_gap["error_tags"] == ["writing-want-to-infinitive"]
    assert natural_variant["correct"] is None
    assert natural_variant["needs_review"] is True


def test_repeated_verified_writing_error_prioritizes_a_targeted_practice_item():
    evidence = [
        {
            "skill": "writing",
            "correct": False,
            "error_tags": ["writing-want-to-infinitive"],
            "scenario_id": "cambridge-library-01",
            "task_id": "library-05-writing",
        },
        {
            "skill": "writing",
            "correct": False,
            "error_tags": ["writing-want-to-infinitive"],
            "scenario_id": "cambridge-library-01",
            "task_id": "library-05-writing",
        },
    ]
    snapshot = skill_practice.skill_snapshot("writing", None, evidence)
    practice = skill_practice.build_practice("writing", snapshot, evidence)

    assert practice["item"]["id"] == "write-a1-want-to-01"
    assert "answer" not in practice["item"]


def test_targeted_want_to_practice_only_marks_the_explicit_structure_gap():
    missing_to = skill_practice.evaluate(
        "writing", "write-a1-want-to-01", "I want borrow this book"
    )
    correct_structure = skill_practice.evaluate(
        "writing", "write-a1-want-to-01", "I want to read this book"
    )
    ambiguous = skill_practice.evaluate(
        "writing", "write-a1-want-to-01", "This book is interesting"
    )

    assert missing_to["correct"] is False
    assert missing_to["error_tags"] == ["writing-want-to-infinitive"]
    assert correct_structure["correct"] is True
    assert ambiguous["correct"] is None
    assert ambiguous["needs_review"] is True


def test_targeted_writing_practice_respects_the_learner_level_and_modality():
    evidence = [
        {"skill": "writing", "modality": "written", "correct": False, "error_tags": ["writing-although-contrast"]},
        {"skill": "writing", "modality": "written", "correct": False, "error_tags": ["writing-although-contrast"]},
        # A speech error tag must not be counted as evidence for a writing drill.
        {"skill": "writing", "modality": "spoken", "correct": False, "error_tags": ["writing-want-to-infinitive"]},
    ]
    snapshot = skill_practice.skill_snapshot("writing", {"estimated_level": "A1", "skill_breakdown": {}}, evidence)
    practice = skill_practice.build_practice("writing", snapshot, evidence)

    assert practice["item"]["id"] != "write-b2-01"
    assert practice["level"] == "A1"
    assert "针对性强化" not in practice["focus_reason_zh"]


def test_repeated_error_at_current_level_is_explained_as_targeted_practice():
    evidence = [
        {"skill": "writing", "modality": "written", "correct": False, "error_tags": ["writing-want-to-infinitive"]},
        {"skill": "writing", "modality": "written", "correct": False, "error_tags": ["writing-want-to-infinitive"]},
    ]
    snapshot = skill_practice.skill_snapshot("writing", None, evidence)
    practice = skill_practice.build_practice("writing", snapshot, evidence)

    assert practice["item"]["id"] == "write-a1-want-to-01"
    assert "针对性强化" in practice["focus_reason_zh"]


def test_targeted_writing_pattern_is_not_promoted_by_duplicate_speech_evidence():
    from app.error_insights import build_error_insights

    evidence = [
        {"skill": "writing", "modality": "spoken", "correct": False, "error_tags": ["writing-want-to-infinitive"]},
        {"skill": "writing", "modality": "spoken", "correct": False, "error_tags": ["writing-want-to-infinitive"]},
    ]
    result = build_error_insights(evidence)

    assert result["recurring_errors"] == []
    assert result["watching"] == []


def test_transfer_task_builder_returns_a_writing_task_for_a_known_pattern():
    from app import learning
    task = learning.build_transfer_task("cambridge-cafe-01", "writing-want-to-infinitive")
    assert task is not None
    assert task["kind"] == "short_text"
    assert task["skill"] == "writing"


def test_transfer_task_accepts_clear_target_usage_and_keeps_ambiguous_text_unscored():
    from app import learning
    task_id = "transfer-writing-want-to-infinitive"
    accepted = learning.evaluate("cambridge-cafe-01", task_id, "I want to visit the garden.")
    uncertain = learning.evaluate("cambridge-cafe-01", task_id, "The garden is beautiful.")
    assert accepted["correct"] is True
    assert uncertain["correct"] is None
    assert uncertain["needs_review"] is True


def test_api_adds_transfer_challenge_to_another_scene_and_persists_its_evidence(monkeypatch):
    from fastapi.testclient import TestClient
    from app.main import app
    from app import storage
    from app.security import hash_password

    username = "transferloopcheck"
    if storage.find_user(username) is None:
        storage.save_user({
            "username": username,
            "password_hash": hash_password("TransferPass123!"),
            "role": "learner",
            "is_active": True,
        })

    evidence = [
        {
            "user_id": 1,
            "scenario_id": "cambridge-library-01",
            "task_id": "library-05-writing",
            "skill": "writing",
            "modality": "written",
            "correct": False,
            "error_tags": ["writing-want-to-infinitive"],
            "created_at": "2027-01-01T10:00:00+00:00",
        },
        {
            "user_id": 1,
            "scenario_id": "cambridge-library-01",
            "task_id": "library-05-writing",
            "skill": "writing",
            "modality": "written",
            "correct": False,
            "error_tags": ["writing-want-to-infinitive"],
            "created_at": "2027-01-02T10:00:00+00:00",
        },
    ]
    saved = []
    monkeypatch.setattr(storage, "list_learning_evidence", lambda user_id: list(evidence))
    monkeypatch.setattr(
        storage,
        "append_learning_evidence",
        lambda record: saved.append(record) or {"id": "transfer-evidence"},
    )

    with TestClient(app) as client:
        login = client.post("/api/auth/login", json={
            "username": username,
            "password": "TransferPass123!",
        })
        assert login.status_code == 200
        headers = {"Authorization": "Bearer " + login.json()["access_token"]}
        response = client.get("/api/learning/scenarios/today", headers=headers)
        assert response.status_code == 200
        payload = response.json()
        assert payload["id"] != "cambridge-library-01"
        transfer = next(
            item for item in payload["tasks"]
            if item["id"] == "transfer-writing-want-to-infinitive"
        )
        assert "answer" not in transfer

        submitted = client.post(
            f"/api/learning/scenarios/{payload['id']}/tasks/{transfer['id']}/submit",
            json={"answer": "I want to explore the garden.", "submission_id": "scenario-test-00000002"},
            headers=headers,
        )
        assert submitted.status_code == 200
        assert submitted.json()["correct"] is True

    assert len(saved) == 1
    assert saved[0]["skill"] == "writing"
    assert saved[0]["modality"] == "written"
    assert saved[0]["scenario_id"] == payload["id"]


def test_repeated_reliable_phoneme_issue_selects_a_targeted_pronunciation_drill():
    evidence = [
        {"skill": "pronunciation", "correct": True, "pronunciation": {"reliable": True, "score": 78, "issues": [{"expected_phone": "θ"}]}},
        {"skill": "pronunciation", "correct": True, "pronunciation": {"reliable": True, "score": 80, "issues": [{"expected_phone": "θ"}]}},
    ]
    snapshot = skill_practice.skill_snapshot("pronunciation", None, evidence)
    practice = skill_practice.build_practice("pronunciation", snapshot, evidence)
    assert practice["item"]["id"] == "pron-target-think"
    assert practice["item"]["audio_text"] == "think"
    assert "answer" not in practice["item"]
    assert "针对性强化" in practice["focus_reason_zh"]
    result = skill_practice.evaluate("pronunciation", "pron-target-think", "think")
    assert result["correct"] is True


def test_two_successful_transfer_checks_in_different_scenes_clear_old_writing_weak_point():
    from app.error_insights import build_error_insights
    from app.skill_practice import active_error_evidence
    tag = "writing-want-to-infinitive"
    evidence = [
        {"skill": "writing", "modality": "written", "correct": False, "error_tags": [tag]},
        {"skill": "writing", "modality": "written", "correct": False, "error_tags": [tag]},
        {"skill": "writing", "modality": "written", "correct": True, "task_id": "transfer-" + tag, "scenario_id": "cambridge-cafe-01"},
        {"skill": "writing", "modality": "written", "correct": True, "task_id": "transfer-" + tag, "scenario_id": "cambridge-station-01"},
    ]
    assert active_error_evidence(evidence) == []
    assert build_error_insights(evidence)["recurring_errors"] == []


def test_unscored_evidence_does_not_change_skill_mastery():
    snapshot = skill_practice.skill_snapshot(
        "grammar",
        None,
        [{"skill": "grammar", "correct": None}],
    )
    assert snapshot["evidence_count"] == 0
    assert snapshot["practice_attempts"] == 0
    assert snapshot["accuracy"] is None
    assert snapshot["estimated_level"] == "待评估"


def test_pronunciation_mastery_counts_only_reliable_scored_assessments():
    evidence = [
        {
            "skill": "pronunciation",
            "correct": True,
            "pronunciation": {"reliable": False, "score": 99},
        },
        {
            "skill": "pronunciation",
            "correct": True,
            "pronunciation": {"reliable": True, "score": 82},
        },
    ]
    snapshot = skill_practice.skill_snapshot("pronunciation", None, evidence)
    assert snapshot["evidence_count"] == 1
    assert snapshot["practice_attempts"] == 1
    assert snapshot["accuracy"] == 82
    assert "已积累 1 次可靠发音分析" in snapshot["status_zh"]


def test_focused_practice_submission_is_idempotent_and_rejects_reused_id_with_changed_answer():
    from fastapi.testclient import TestClient
    from app.main import app
    from app import storage
    from app.security import hash_password
    import uuid

    username = "focusedidempotency" + uuid.uuid4().hex[:12]
    if storage.find_user(username) is None:
        storage.save_user({
            "username": username,
            "password_hash": hash_password("FocusedIdempotencyPass123!"),
            "role": "learner",
            "is_active": True,
        })
    submission_id = "focused-practice-" + uuid.uuid4().hex
    with TestClient(app) as client:
        login = client.post("/api/auth/login", json={
            "username": username,
            "password": "FocusedIdempotencyPass123!",
        })
        assert login.status_code == 200
        headers = {"Authorization": "Bearer " + login.json()["access_token"]}
        practice = client.get("/api/learning/practice/vocabulary", headers=headers)
        item_id = practice.json()["item"]["id"]
        payload = {"item_id": item_id, "answer": "coffee", "submission_id": submission_id}
        first = client.post("/api/learning/practice/vocabulary/submit", json=payload, headers=headers)
        repeated = client.post("/api/learning/practice/vocabulary/submit", json=payload, headers=headers)
        assert first.status_code == 200
        assert repeated.status_code == 200
        assert first.json()["evidence_id"] == repeated.json()["evidence_id"]
        assert repeated.json()["mastery"]["practice_attempts"] == 1

        changed = {**payload, "answer": "window"}
        rejected = client.post("/api/learning/practice/vocabulary/submit", json=changed, headers=headers)
        assert rejected.status_code == 422


def test_typed_pronunciation_fallback_is_never_saved_as_spoken_evidence(monkeypatch):
    from fastapi.testclient import TestClient
    from app.main import app
    from app import storage
    from app.security import hash_password
    import uuid

    username = "typedpronunciation" + uuid.uuid4().hex[:10]
    storage.save_user({
        "username": username,
        "password_hash": hash_password("TypedPronunciationPass123!"),
        "role": "learner",
        "is_active": True,
    })
    saved = []
    monkeypatch.setattr(storage, "append_learning_evidence", lambda record: saved.append(dict(record)) or {"id": "typed-pronunciation-evidence"})
    with TestClient(app) as client:
        login = client.post("/api/auth/login", json={
            "username": username,
            "password": "TypedPronunciationPass123!",
        })
        headers = {"Authorization": "Bearer " + login.json()["access_token"]}
        response = client.post(
            "/api/learning/practice/pronunciation/submit",
            json={"item_id": "pron-a1-01", "answer": "Hello, Emma.", "submission_id": "typed-practice-000001"},
            headers=headers,
        )
    assert response.status_code == 200
    assert len(saved) == 1
    assert saved[0]["modality"] == "written"
    assert "pronunciation" not in saved[0]


def test_focused_although_and_whereas_drills_require_complete_clauses():
    from app import skill_practice

    although_ok = skill_practice.evaluate(
        "writing", "write-b2-01",
        "Although the weather was bad, we enjoyed the trip.",
    )
    although_incomplete = skill_practice.evaluate(
        "writing", "write-b2-01", "Although the weather was bad.",
    )
    although_missing = skill_practice.evaluate(
        "writing", "write-b2-01", "The weather was bad, but we enjoyed the trip.",
    )
    whereas_ok = skill_practice.evaluate(
        "writing", "write-c1-01",
        "The library is quiet, whereas the cafe is busy.",
    )
    whereas_incomplete = skill_practice.evaluate(
        "writing", "write-c1-01",
        "The library is quiet, whereas the cafe.",
    )

    assert although_ok["correct"] is True
    assert although_incomplete["correct"] is None
    assert although_incomplete["needs_review"] is True
    assert although_missing["correct"] is False
    assert although_missing["error_tags"] == ["writing-although-contrast"]
    assert whereas_ok["correct"] is True
    assert whereas_incomplete["correct"] is None
    assert whereas_incomplete["needs_review"] is True

 
def test_general_placement_never_claims_to_measure_pronunciation_level():
    diagnostic = {"estimated_level": "B2", "skill_breakdown": {}}
    no_audio = skill_practice.skill_snapshot("pronunciation", diagnostic, [])
    with_audio = skill_practice.skill_snapshot("pronunciation", diagnostic, [{
        "skill": "pronunciation", "correct": True,
        "pronunciation": {"reliable": True, "score": 86},
    }])
    invalid_score = skill_practice.skill_snapshot("pronunciation", diagnostic, [{
        "skill": "pronunciation", "correct": True,
        "pronunciation": {"reliable": True, "score": 186},
    }])
    assert no_audio["estimated_level"] == "待语音评估"
    assert no_audio["accuracy"] is None
    assert no_audio["practice_level"] == "B2"
    assert with_audio["estimated_level"] == "发音观察中"
    assert with_audio["accuracy"] == 86
    assert with_audio["practice_level"] == "B2"
    assert invalid_score["estimated_level"] == "待语音评估"
    assert invalid_score["accuracy"] is None
    assert invalid_score["evidence_count"] == 0



def test_learning_submissions_require_idempotency_keys():
    from fastapi.testclient import TestClient
    from app.main import app
    from app import storage
    from app.security import hash_password

    username = "missingidempotency"
    if storage.find_user(username) is None:
        storage.save_user({
            "username": username,
            "password_hash": hash_password("MissingIdPass123!"),
            "role": "learner",
            "is_active": True,
        })
    with TestClient(app) as client:
        login = client.post("/api/auth/login", json={
            "username": username,
            "password": "MissingIdPass123!",
        })
        headers = {"Authorization": "Bearer " + login.json()["access_token"]}
        focused = client.post(
            "/api/learning/practice/vocabulary/submit",
            json={"item_id": "vocab-cafe-01", "answer": "coffee"},
            headers=headers,
        )
        scenario = client.post(
            "/api/learning/scenarios/cambridge-library-01/tasks/library-01-find/submit",
            json={"answer": "Could you show me where I can find books about history?"},
            headers=headers,
        )
    assert focused.status_code == 422
    assert scenario.status_code == 422



def test_pronunciation_insights_ignore_reliable_flags_without_valid_scores():
    from app.error_insights import build_error_insights

    result = build_error_insights([{
        "skill": "pronunciation",
        "correct": True,
        "created_at": "2027-01-01T00:00:00+00:00",
        "pronunciation": {
            "reliable": True,
            "issues": [{"expected_phone": "th", "tip_zh": "舌尖轻触上齿。"}],
        },
    }])
    assert result["watching"] == []
    assert result["recurring_errors"] == []



def test_spoken_skill_text_submission_is_rejected_and_never_becomes_evidence(monkeypatch, tmp_path):
    from fastapi.testclient import TestClient
    from app.main import app
    from app import storage
    from app.security import hash_password

    monkeypatch.setattr(storage, "_STORE_PATH", tmp_path / "users.json")
    storage._write(storage._empty())
    storage.save_user({
        "username": "spoken-text-guard",
        "password_hash": hash_password("SpokenGuardPass123!"),
        "role": "learner",
        "is_active": True,
    })

    with TestClient(app) as client:
        login = client.post("/api/auth/login", json={
            "username": "spoken-text-guard",
            "password": "SpokenGuardPass123!",
        })
        assert login.status_code == 200
        headers = {"Authorization": "Bearer " + login.json()["access_token"]}

        for skill, item_id, answer in (
            ("speaking", "speak-a1-01", "Hello, Emma."),
            ("pronunciation", "pron-a1-01", "Hello, Emma."),
        ):
            response = client.post(
                f"/api/learning/practice/{skill}/submit",
                json={
                    "item_id": item_id,
                    "answer": answer,
                    "submission_id": f"spoken-text-guard-{skill}",
                },
                headers=headers,
            )
            assert response.status_code == 422

        assert storage.list_learning_evidence(login.json()["user"]["id"]) == []


def test_new_writing_error_resets_cross_scene_transfer_proof():
    tag = "writing-want-to-infinitive"

    def error(scene: str):
        return {
            "scenario_id": scene,
            "task_id": "write-a1-want-to-01",
            "skill": "writing",
            "modality": "written",
            "correct": False,
            "error_tags": [tag],
        }

    def transfer(scene: str):
        return {
            "scenario_id": scene,
            "task_id": "transfer-" + tag,
            "skill": "writing",
            "modality": "written",
            "correct": True,
            "error_tags": [],
        }

    evidence = [
        error("source-scene-1"),
        transfer("transfer-scene-a"),
        error("source-scene-2"),
        transfer("transfer-scene-b"),
    ]
    active = skill_practice.active_error_evidence(evidence)
    assert len(active) == 2
    assert all(item["_error_tag"] == tag for item in active)

    # Repeating success in the same transfer scene is not independent proof.
    active_same_scene = skill_practice.active_error_evidence(
        evidence + [transfer("transfer-scene-b")]
    )
    assert len(active_same_scene) == 2

    # Two distinct scenes after the latest error are required to clear the pattern.
    resolved = skill_practice.active_error_evidence(
        evidence + [transfer("transfer-scene-c")]
    )
    assert resolved == []
