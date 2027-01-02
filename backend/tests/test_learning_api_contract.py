from __future__ import annotations

from fastapi.testclient import TestClient

from app import storage
from app.main import app
from app.security import hash_password


def _client_for_learner(monkeypatch, tmp_path):
    monkeypatch.setattr(storage, "_STORE_PATH", tmp_path / "users.json")
    storage._write(storage._empty())
    storage.save_user({
        "username": "scenariocheck",
        "password_hash": hash_password("ScenarioPass123!"),
        "role": "learner",
        "is_active": True,
    })
    client = TestClient(app)
    login = client.post("/api/auth/login", json={
        "username": "scenariocheck",
        "password": "ScenarioPass123!",
    })
    assert login.status_code == 200
    client.headers.update({"Authorization": "Bearer " + login.json()["access_token"]})
    return client


def test_today_scenario_api_returns_complete_frontend_contract(monkeypatch, tmp_path):
    client = _client_for_learner(monkeypatch, tmp_path)
    response = client.get("/api/learning/scenarios/today?scenario_id=cambridge-library-01")
    assert response.status_code == 200
    assert response.headers["X-EJ-API-Fingerprint"] == "english-journey-api-0.4.13-adaptive-growth-kokoro-v1-recording-proof-v11-private-listening-audio"
    assert response.headers["X-EJ-Scenario-ID"] == "cambridge-library-01"
    assert response.headers["X-EJ-Requested-Scenario-ID"] == "cambridge-library-01"
    assert response.headers["Cache-Control"] == "private, no-store"

    body = response.json()
    assert body["id"] == "cambridge-library-01"
    assert body["tasks"]
    assert len(body["tasks"]) == len(body["dialogues"])
    assert body["dialogue_task_ids"] == [task["id"] for task in body["tasks"]]
    assert len(set(body["dialogue_task_ids"])) == len(body["dialogue_task_ids"])
    for task, dialogue, dialogue_task_id in zip(body["tasks"], body["dialogues"], body["dialogue_task_ids"], strict=True):
        assert dialogue_task_id == task["id"]
        assert task["id"]
        assert task["kind"]
        assert task["prompt"]
        assert len(dialogue) >= 2
        speakers = {line["speaker"] for line in dialogue}
        assert "leon" in speakers
        assert len(speakers) >= 2
        assert all(line["text"] and line["translation_zh"] for line in dialogue)


def test_default_today_scenario_api_never_returns_an_empty_lesson(monkeypatch, tmp_path):
    client = _client_for_learner(monkeypatch, tmp_path)
    response = client.get("/api/learning/scenarios/today")
    assert response.status_code == 200
    body = response.json()
    assert body["id"]
    assert len(body["tasks"]) > 0
    assert len(body["dialogues"]) == len(body["tasks"])


def test_transfer_task_is_returned_with_its_own_complete_dialogue_and_task_id(monkeypatch, tmp_path):
    client = _client_for_learner(monkeypatch, tmp_path)

    monkeypatch.setattr(
        "app.main.error_insights.build_error_insights",
        lambda evidence: {
            "recurring_errors": [{
                "domain": "written",
                "pattern_tag": "writing-want-to-infinitive",
            }]
        },
    )

    response = client.get("/api/learning/scenarios/today?scenario_id=cambridge-library-01")
    assert response.status_code == 200
    body = response.json()

    transfer_index = next(
        index for index, task in enumerate(body["tasks"])
        if task["id"] == "transfer-writing-want-to-infinitive"
    )
    assert body["dialogue_task_ids"][transfer_index] == body["tasks"][transfer_index]["id"]
    transfer_dialogue = body["dialogues"][transfer_index]
    assert len(transfer_dialogue) >= 2
    assert {line["speaker"] for line in transfer_dialogue} == {"emma", "leon"}
    assert all(line["text"].strip() and line["translation_zh"].strip() for line in transfer_dialogue)



def test_focused_speech_recording_submission_is_idempotent(monkeypatch, tmp_path):
    from app import speech_service
    from fastapi.testclient import TestClient

    client = _client_for_learner(monkeypatch, tmp_path)
    monkeypatch.setattr(
        speech_service,
        "transcribe_upload",
        lambda *args, **kwargs: {"transcript": "Hello, Emma.", "engine": "test-local"},
    )
    payload = {
        "item_id": "speak-a1-01",
        "submission_id": "focused-speech-idempotency-0001",
    }
    first = client.post(
        "/api/learning/practice/speaking/submit-recording",
        data=payload,
        files={"audio": ("speech.webm", b"fake-audio", "audio/webm")},
    )
    replay = client.post(
        "/api/learning/practice/speaking/submit-recording",
        data=payload,
        files={"audio": ("speech.webm", b"fake-audio", "audio/webm")},
    )
    assert first.status_code == 200
    assert replay.status_code == 200
    assert replay.json().get("duplicate_submission") is True
    evidence = client.get("/api/learning/overview")
    focused = [item for item in evidence.json()["evidence"] if item["source"] == "focused_practice_recording"]
    assert len(focused) == 1


def test_focused_speech_submission_id_cannot_be_reused_for_different_answer(monkeypatch, tmp_path):
    from app import speech_service

    client = _client_for_learner(monkeypatch, tmp_path)
    transcripts = iter(["Hello, Emma.", "Hi, Emma."])
    monkeypatch.setattr(
        speech_service,
        "transcribe_upload",
        lambda *args, **kwargs: {"transcript": next(transcripts), "engine": "test-local"},
    )
    submission_id = "focused-speech-idempotency-0002"
    first = client.post(
        "/api/learning/practice/speaking/submit-recording",
        data={"item_id": "speak-a1-01", "submission_id": submission_id},
        files={"audio": ("speech.webm", b"fake-audio", "audio/webm")},
    )
    conflicting = client.post(
        "/api/learning/practice/speaking/submit-recording",
        data={"item_id": "speak-a1-01", "submission_id": submission_id},
        files={"audio": ("speech.webm", b"fake-audio", "audio/webm")},
    )
    assert first.status_code == 200
    assert conflicting.status_code == 422


def test_scenario_speaking_requires_user_bound_recording_proof(monkeypatch, tmp_path):
    from app import speech_service

    client = _client_for_learner(monkeypatch, tmp_path)
    scenario_id = "cambridge-cafe-01"
    task_id = "cafe-01-choice"
    transcript = "Yes, that would be lovely."
    typed = client.post(
        f"/api/learning/scenarios/{scenario_id}/tasks/{task_id}/submit",
        json={"answer": transcript, "submission_id": "scene-speech-typed-0001"},
    )
    assert typed.status_code == 422
    assert "录音" in typed.json()["detail"]

    monkeypatch.setattr(
        speech_service,
        "transcribe_upload",
        lambda *args, **kwargs: {"transcript": transcript, "engine": "test-local"},
    )
    recording = client.post(
        "/api/learning/speech/transcribe",
        data={"scenario_id": scenario_id, "task_id": task_id},
        files={"audio": ("speech.webm", b"fake-audio", "audio/webm")},
    )
    assert recording.status_code == 200
    token = recording.json()["speech_evidence_token"]

    submitted = client.post(
        f"/api/learning/scenarios/{scenario_id}/tasks/{task_id}/submit",
        json={
            "answer": transcript,
            "submission_id": "scene-speech-recorded-0001",
            "speech_evidence_token": token,
        },
    )
    assert submitted.status_code == 200
    assert submitted.json()["correct"] is True
    evidence = client.get("/api/learning/overview").json()["evidence"]
    spoken = next(item for item in evidence if item["task_id"] == task_id)
    assert spoken["modality"] == "spoken"


def test_listening_script_is_hidden_and_audio_is_served_separately(monkeypatch, tmp_path):
    from app import local_tts

    client = _client_for_learner(monkeypatch, tmp_path)
    scenario_id = "cambridge-campus-01"
    task_id = "campus-07-event"
    scenario = client.get(f"/api/learning/scenarios/today?scenario_id={scenario_id}")
    assert scenario.status_code == 200
    task = next(item for item in scenario.json()["tasks"] if item["id"] == task_id)
    assert task["skill"] == "listening"
    assert "audio_text" not in task

    captured = {}
    monkeypatch.setattr(
        local_tts,
        "synthesize_wav",
        lambda text, character, speed_factor: captured.update({
            "text": text, "character": character, "speed_factor": speed_factor
        }) or b"RIFF-protected-listening-audio",
    )
    audio = client.get(f"/api/learning/scenarios/{scenario_id}/tasks/{task_id}/audio")
    assert audio.status_code == 200
    assert audio.headers["content-type"] == "audio/wav"
    assert audio.content == b"RIFF-protected-listening-audio"
    assert captured["text"] == "The photography society’s first meeting will take place this Saturday afternoon."
    assert captured["character"] == "emma"


def test_focused_listening_script_is_hidden_and_audio_is_served_separately(monkeypatch, tmp_path):
    from app import local_tts

    client = _client_for_learner(monkeypatch, tmp_path)
    practice = client.get("/api/learning/practice/listening")
    assert practice.status_code == 200
    item = practice.json()["item"]
    assert item["kind"] == "listen_choice"
    assert "audio_text" not in item

    captured = {}
    monkeypatch.setattr(
        local_tts,
        "synthesize_wav",
        lambda text, character, speed_factor: captured.update({
            "text": text, "character": character, "speed_factor": speed_factor
        }) or b"RIFF-focused-listening-audio",
    )
    audio = client.get(f"/api/learning/practice/listening/{item['id']}/audio")
    assert audio.status_code == 200
    assert audio.headers["content-type"] == "audio/wav"
    assert audio.content == b"RIFF-focused-listening-audio"
    assert captured["text"] == "I'd like a cup of tea, please."
    assert captured["character"] == "emma"
