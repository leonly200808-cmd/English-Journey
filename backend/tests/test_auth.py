import os
import tempfile
import pytest
from pathlib import Path

_TEST_DIR = tempfile.TemporaryDirectory()
os.environ["USER_STORE_PATH"] = str(Path(_TEST_DIR.name) / "users.json")
os.environ["SESSION_HOURS"] = "1"

from fastapi.testclient import TestClient

from app import storage
from app.main import app
from app.security import hash_password


def setup_module():
    if storage.find_user("Leon") is None:
        storage.create_owner_once(hash_password("TestPass123!"))


def test_login_accepts_valid_credentials_and_returns_owner_role():
    with TestClient(app) as client:
        response = client.post("/api/auth/login", json={"username": "Leon", "password": "TestPass123!"})
        assert response.status_code == 200
        assert response.json()["user"]["role"] == "super_admin"
        assert response.json()["user"]["username"] == "Leon"


def test_login_rejects_wrong_password():
    with TestClient(app) as client:
        response = client.post("/api/auth/login", json={"username": "Leon", "password": "WrongPassword!"})
        assert response.status_code == 401


def test_owner_is_the_only_super_admin_gate():
    with TestClient(app) as client:
        response = client.post("/api/auth/login", json={"username": "Leon", "password": "TestPass123!"})
        token = response.json()["access_token"]
        allowed = client.get("/api/admin/users", headers={"Authorization": "Bearer " + token})
        assert allowed.status_code == 200


def test_non_owner_cannot_access_super_admin_api():
    storage.save_user({"username": "learner1", "password_hash": hash_password("LearnerPass123!"), "role": "learner", "is_active": True})
    with TestClient(app) as client:
        response = client.post("/api/auth/login", json={"username": "learner1", "password": "LearnerPass123!"})
        token = response.json()["access_token"]
        denied = client.get("/api/admin/users", headers={"Authorization": "Bearer " + token})
        assert denied.status_code == 403


def test_owner_cannot_be_demoted_or_disabled():
    with TestClient(app) as client:
        response = client.post("/api/auth/login", json={"username": "Leon", "password": "TestPass123!"})
        token = response.json()["access_token"]
        headers = {"Authorization": "Bearer " + token}
        assert client.patch("/api/admin/users/1/role?role=admin", headers=headers).status_code == 400
        assert client.patch("/api/admin/users/1/status?active=false", headers=headers).status_code == 400


def test_logout_revokes_token():
    with TestClient(app) as client:
        response = client.post("/api/auth/login", json={"username": "Leon", "password": "TestPass123!"})
        token = response.json()["access_token"]
        headers = {"Authorization": "Bearer " + token}
        assert client.post("/api/auth/logout", headers=headers).status_code == 200
        assert client.get("/api/auth/me", headers=headers).status_code == 401


def test_learning_scenario_hides_answer_key_and_records_owner_evidence():
    with TestClient(app) as client:
        login = client.post("/api/auth/login", json={"username": "Leon", "password": "TestPass123!"})
        headers = {"Authorization": "Bearer " + login.json()["access_token"]}
        scenario = client.get("/api/learning/scenarios/today?scenario_id=cambridge-cafe-01", headers=headers)
        assert scenario.status_code == 200
        assert len(scenario.json()["tasks"]) >= 8
        task = scenario.json()["tasks"][0]
        assert task["kind"] == "spoken_response"
        assert "answer" not in task
        assert "feedback_zh" not in task
        from app.learning import find_scenario
        expected = find_scenario("cambridge-cafe-01")["tasks"][0]["accepted_answers"][0]
        # A spoken-response task cannot be completed by typing a model answer.
        typed_speech = client.post(
            "/api/learning/scenarios/cambridge-cafe-01/tasks/cafe-01-choice/submit",
            json={"answer": expected, "submission_id": "auth-learning-scene-0001"}, headers=headers,
        )
        assert typed_speech.status_code == 422

        submitted = client.post(
            "/api/learning/scenarios/cambridge-cafe-01/tasks/cafe-03-fill/submit",
            json={"answer": "a", "submission_id": "auth-learning-scene-0002"}, headers=headers,
        )
        assert submitted.status_code == 200
        assert submitted.json()["correct"] is True
        overview = client.get("/api/learning/overview", headers=headers)
        assert overview.json()["completed_tasks"] >= 1
        assert overview.json()["correct_tasks"] >= 1


def test_learning_api_requires_authentication():
    with TestClient(app) as client:
        assert client.get("/api/learning/scenarios/today").status_code == 401


def test_diagnostic_hides_answers_and_returns_initial_level():
    with TestClient(app) as client:
        login = client.post("/api/auth/login", json={"username": "Leon", "password": "TestPass123!"})
        headers = {"Authorization": "Bearer " + login.json()["access_token"]}
        assessment = client.get("/api/learning/diagnostic", headers=headers)
        assert assessment.status_code == 200
        questions = assessment.json()["questions"]
        assert len(questions) == 9
        assert all("answer" not in question for question in questions)
        answers = {question["id"]: (question["options"][0]["id"] if question.get("options") else "I'd like a hot coffee, please.") for question in questions}
        answers.update({"grammar-01": "b", "grammar-02": "b", "vocab-02": "b", "grammar-03": "b"})
        result = client.post("/api/learning/diagnostic/submit", json=answers, headers=headers)
        assert result.status_code == 200
        assert result.json()["total"] == 9
        assert result.json()["estimated_level"] in {"A1", "A2", "B1", "B2"}
        saved = client.get("/api/learning/diagnostic/result", headers=headers)
        assert saved.json()["score"] == result.json()["score"]
        plan = client.get("/api/learning/plan", headers=headers)
        assert plan.status_code == 200
        assert plan.json()["daily_goal_minutes"] == 60
        assert plan.json()["adaptive"] is True
        assert plan.json()["priority_skills"]


def test_diagnostic_requires_all_answers():
    with TestClient(app) as client:
        login = client.post("/api/auth/login", json={"username": "Leon", "password": "TestPass123!"})
        headers = {"Authorization": "Bearer " + login.json()["access_token"]}
        response = client.post("/api/learning/diagnostic/submit", json={"vocab-01": "a"}, headers=headers)
        assert response.status_code == 422


def test_diagnostic_requires_authentication():
    with TestClient(app) as client:
        assert client.get("/api/learning/diagnostic").status_code == 401


def test_adaptive_plan_uses_diagnostic_and_real_learning_evidence():
    if storage.find_user("planlearner") is None:
        storage.save_user({"username": "planlearner", "password_hash": hash_password("PlanPass123!"), "role": "learner", "is_active": True})
    with TestClient(app) as client:
        login = client.post("/api/auth/login", json={"username": "planlearner", "password": "PlanPass123!"})
        headers = {"Authorization": "Bearer " + login.json()["access_token"]}
        before = client.get("/api/learning/plan", headers=headers)
        assert before.status_code == 200
        assessment = client.get("/api/learning/diagnostic", headers=headers).json()
        answers = {question["id"]: (question["options"][0]["id"] if question.get("options") else "I'd like a hot coffee, please.") for question in assessment["questions"]}
        answers.update({"grammar-01": "a", "grammar-02": "a", "vocab-02": "b", "grammar-03": "a"})
        assert client.post("/api/learning/diagnostic/submit", json=answers, headers=headers).status_code == 200
        after = client.get("/api/learning/plan", headers=headers)
        assert after.json()["has_diagnostic"] is True
        assert after.json()["estimated_level"] in {"A1", "A2", "B1", "B2"}
        assert after.json()["daily_goal_minutes"] == 60
        assert after.json()["adaptive"] is True
        assert after.json()["priority_skills"]
        assert after.json()["daily_blocks"]
        personalized = client.get("/api/learning/scenarios/today", headers=headers)
        assert personalized.status_code == 200
        # The selected scene may vary with verified priorities and scene history,
        # but each authored task must remain paired with its own dialogue.
        from app.learning import find_scenario
        authored = find_scenario(personalized.json()["id"])
        assert authored is not None
        assert [task["id"] for task in personalized.json()["tasks"]] == [
            task["id"] for task in authored["tasks"]
        ]
        assert len(personalized.json()["dialogues"]) == len(personalized.json()["tasks"])


def test_learning_overview_counts_unique_tasks_not_retries():
    with TestClient(app) as client:
        login = client.post("/api/auth/login", json={"username": "Leon", "password": "TestPass123!"})
        headers = {"Authorization": "Bearer " + login.json()["access_token"]}
        before = client.get("/api/learning/overview", headers=headers).json()
        endpoint = "/api/learning/scenarios/cambridge-cafe-01/tasks/cafe-05-grammar/submit"
        for index, answer in enumerate(("a", "b")):
            assert client.post(endpoint, json={"answer": answer, "submission_id": f"auth-retry-submission-{index:02d}"}, headers=headers).status_code == 200
        overview = client.get("/api/learning/overview", headers=headers).json()
        assert overview["completed_tasks"] - before["completed_tasks"] == 1
        assert overview["total_attempts"] - before["total_attempts"] == 2


def test_vocabulary_lookup_is_recorded_and_enters_review_queue():
    with TestClient(app) as client:
        login = client.post("/api/auth/login", json={"username": "Leon", "password": "TestPass123!"})
        headers = {"Authorization": "Bearer " + login.json()["access_token"]}
        for context in ("Emma asks about the seat.", "Read the cafe dialogue again."):
            response = client.post("/api/learning/words/lookup", json={"word": "window", "context": context}, headers=headers)
            assert response.status_code == 200
        assert response.json()["meaning"] == "窗户"
        assert response.json()["lookup_count"] == 2
        assert response.json()["added_to_review"] is True
        queue = client.get("/api/learning/review", headers=headers)
        assert queue.status_code == 200
        item = next(item for item in queue.json()["items"] if item["word"] == "window")
        assert item["lookup_count"] == 2
        assert len(item["contexts"]) == 2


def test_vocabulary_lookup_requires_authentication():
    with TestClient(app) as client:
        assert client.post("/api/learning/words/lookup", json={"word": "window"}).status_code == 401


def test_daily_scenarios_rotate_without_repeating_completed_scenes(monkeypatch, tmp_path):
    monkeypatch.setattr(storage, "_STORE_PATH", tmp_path / "scenario-rotation.json")
    storage._write(storage._empty())
    storage.create_owner_once(hash_password("TestPass123!"))
    from app import learning

    with TestClient(app) as client:
        login = client.post("/api/auth/login", json={"username": "Leon", "password": "TestPass123!"})
        headers = {"Authorization": "Bearer " + login.json()["access_token"]}

        from app import speech_service
        monkeypatch.setattr(
            speech_service,
            "transcribe_upload",
            lambda upload: {"transcript": upload.file.read().decode("utf-8"), "engine": "test-local"},
        )

        def submit_all_valid_answers(public_scenario):
            authored = learning.find_scenario(public_scenario["id"])
            authored_tasks = {item["id"]: item for item in authored["tasks"]}
            for task in public_scenario["tasks"]:
                source = authored_tasks[task["id"]]
                answer = source["accepted_answers"][0] if source["kind"] in {"short_text", "spoken_response"} else source["answer"]
                payload = {"answer": answer, "submission_id": f"auth-scene-{public_scenario['id']}-{task['id']}"}
                if source["kind"] == "spoken_response":
                    recorded = client.post(
                        "/api/learning/speech/transcribe",
                        data={"scenario_id": public_scenario["id"], "task_id": task["id"]},
                        files={"audio": ("answer.wav", answer.encode("utf-8"), "audio/wav")},
                        headers=headers,
                    )
                    assert recorded.status_code == 200
                    payload["speech_evidence_token"] = recorded.json()["speech_evidence_token"]
                response = client.post(
                    f"/api/learning/scenarios/{public_scenario['id']}/tasks/{task['id']}/submit",
                    json=payload,
                    headers=headers,
                )
                assert response.status_code == 200
                assert response.json()["correct"] is True

        seen = set()
        for _ in learning.SCENARIOS:
            current = client.get("/api/learning/scenarios/today", headers=headers).json()
            assert current["id"] not in seen
            seen.add(current["id"])
            assert len(current["tasks"]) == len(current["dialogues"])
            submit_all_valid_answers(current)

        assert seen == {item["id"] for item in learning.SCENARIOS}
        cycled = client.get("/api/learning/scenarios/today", headers=headers).json()
        assert cycled["id"] in seen
        station = learning.find_scenario("cambridge-station-01")
        listening = next(task for task in station["tasks"] if task["skill"] == "listening")
        assert listening["audio_text"] == "The train leaves at quarter past nine."


def test_default_json_store_path_is_independent_of_working_directory(monkeypatch):
    from app import storage as storage_module
    monkeypatch.delenv("USER_STORE_PATH", raising=False)
    assert str(storage_module._resolve_store_path()).endswith("backend/data/users.json")


def test_daily_goal_preference_changes_adaptive_plan_and_is_account_scoped():
    with TestClient(app) as client:
        login = client.post("/api/auth/login", json={"username": "Leon", "password": "TestPass123!"})
        headers = {"Authorization": "Bearer " + login.json()["access_token"]}
        assert client.get("/api/profile/preferences", headers=headers).json()["daily_goal_minutes"] == 60
        saved = client.put("/api/profile/preferences", json={"daily_goal_minutes": 45}, headers=headers)
        assert saved.status_code == 200
        plan = client.get("/api/learning/plan", headers=headers).json()
        assert plan["daily_goal_minutes"] == 45
        assert sum(block["minutes"] for block in plan["daily_blocks"]) == 45
        assert client.put("/api/profile/preferences", json={"daily_goal_minutes": 5}, headers=headers).status_code == 422


def test_written_response_is_checked_without_exposing_answer_key():
    from app.learning import public_scenario, find_scenario, evaluate
    scenario = find_scenario("cambridge-library-01")
    public = public_scenario(scenario)
    task = next(item for item in public["tasks"] if item["kind"] == "short_text")
    assert "accepted_answers" not in task
    assert "answer" not in task
    result = evaluate("cambridge-library-01", "library-05-writing", "  I'd like to borrow this book, please.  ")
    assert result["correct"] is True
    wrong = evaluate("cambridge-library-01", "library-05-writing", "I want borrow book")
    assert wrong["correct"] is False
    assert wrong["error_tags"] == ["writing-want-to-infinitive"]



def test_legacy_first_run_setup_routes_are_not_registered():
    with TestClient(app) as client:
        assert client.get("/api/auth/setup-status").status_code == 404
        assert client.post(
            "/api/auth/bootstrap",
            json={"password": "NeverCreateThis123!", "confirmation": "NeverCreateThis123!"},
        ).status_code == 404


def test_change_password_revokes_all_existing_sessions():
    if storage.find_user("passwordchange") is None:
        storage.save_user({"username": "passwordchange", "password_hash": hash_password("InitialPass123!"), "role": "learner", "is_active": True})
    with TestClient(app) as client:
        login = client.post("/api/auth/login", json={"username": "passwordchange", "password": "InitialPass123!"})
        token = login.json()["access_token"]
        headers = {"Authorization": "Bearer " + token}
        changed = client.post(
            "/api/auth/change-password",
            json={"current_password": "InitialPass123!", "new_password": "ChangedPass123!"},
            headers=headers,
        )
        assert changed.status_code == 200
        assert client.get("/api/auth/me", headers=headers).status_code == 401
        assert client.post("/api/auth/login", json={"username": "passwordchange", "password": "InitialPass123!"}).status_code == 401
        replacement = client.post("/api/auth/login", json={"username": "passwordchange", "password": "ChangedPass123!"})
        assert replacement.status_code == 200


def test_change_password_rejects_wrong_current_password_without_revoking_session():
    if storage.find_user("wrongpasswordchange") is None:
        storage.save_user({"username": "wrongpasswordchange", "password_hash": hash_password("InitialPass123!"), "role": "learner", "is_active": True})
    with TestClient(app) as client:
        login = client.post("/api/auth/login", json={"username": "wrongpasswordchange", "password": "InitialPass123!"})
        token = login.json()["access_token"]
        headers = {"Authorization": "Bearer " + token}
        changed = client.post(
            "/api/auth/change-password",
            json={"current_password": "WrongCurrentPass!", "new_password": "AnotherPass123!"},
            headers=headers,
        )
        assert changed.status_code == 400
        assert client.get("/api/auth/me", headers=headers).status_code == 200


def test_diagnostic_includes_private_scored_writing_task():
    from app import diagnostic as diagnostic_module
    public = diagnostic_module.public_assessment()
    writing = next(item for item in public["questions"] if item["id"] == "writing-01")
    assert writing["kind"] == "short_text"
    assert "accepted_answers" not in writing
    answers = {item["id"]: (item["options"][0]["id"] if item.get("options") else "I'd like a hot coffee, please.") for item in public["questions"]}
    result = diagnostic_module.evaluate(answers)
    assert result["skill_breakdown"]["writing"] == {"correct": 1, "total": 1}



def test_public_registration_creates_learner_and_allows_login():
    with TestClient(app) as client:
        registered = client.post(
            "/api/auth/register",
            json={"username": "newlearner", "password": "NewLearnerPass123!"},
        )
        assert registered.status_code == 201
        assert registered.json()["username"] == "newlearner"
        assert registered.json()["role"] == "learner"
        assert "password_hash" not in registered.json()
        login = client.post(
            "/api/auth/login",
            json={"username": "newlearner", "password": "NewLearnerPass123!"},
        )
        assert login.status_code == 200
        assert login.json()["user"]["role"] == "learner"


def test_public_registration_rejects_duplicate_names_case_insensitively_and_reserved_owner():
    with TestClient(app) as client:
        first = client.post(
            "/api/auth/register",
            json={"username": "uniquelearner", "password": "UniqueLearner123!"},
        )
        assert first.status_code == 201
        duplicate = client.post(
            "/api/auth/register",
            json={"username": "UNIQUELEARNER", "password": "AnotherLearner123!"},
        )
        assert duplicate.status_code == 409
        reserved = client.post(
            "/api/auth/register",
            json={"username": "Leon", "password": "AnotherLearner123!"},
        )
        assert reserved.status_code == 409
        assert storage.find_user("Leon")["role"] == "super_admin"


def test_public_registration_cannot_assign_privileged_role_or_use_weak_password():
    with TestClient(app) as client:
        privileged = client.post(
            "/api/auth/register",
            json={"username": "tryadmin", "password": "StrongPassword123!", "role": "admin"},
        )
        assert privileged.status_code == 201
        assert privileged.json()["role"] == "learner"
        weak = client.post(
            "/api/auth/register",
            json={"username": "weakpass", "password": "short"},
        )
        assert weak.status_code == 422

def test_learning_records_are_isolated_between_authenticated_users():
    learners = (
        ("isolation_a", "IsolationPassA123!"),
        ("isolation_b", "IsolationPassB123!"),
    )
    for username, password in learners:
        if storage.find_user(username) is None:
            storage.save_user({
                "username": username,
                "password_hash": hash_password(password),
                "role": "learner",
                "is_active": True,
            })

    with TestClient(app) as client:
        headers_by_user = {}
        for username, password in learners:
            login = client.post(
                "/api/auth/login",
                json={"username": username, "password": password},
            )
            assert login.status_code == 200
            headers_by_user[username] = {
                "Authorization": "Bearer " + login.json()["access_token"]
            }

        owner_headers = headers_by_user["isolation_a"]
        other_headers = headers_by_user["isolation_b"]

        # Personal preferences must remain private to each account as well.
        saved_goal = client.put(
            "/api/profile/preferences",
            json={"daily_goal_minutes": 45},
            headers=owner_headers,
        )
        assert saved_goal.status_code == 200
        assert client.get("/api/profile/preferences", headers=owner_headers).json()["daily_goal_minutes"] == 45
        assert client.get("/api/profile/preferences", headers=other_headers).json()["daily_goal_minutes"] == 60

        # User A creates learning evidence and a vocabulary review record.
        submitted = client.post(
            "/api/learning/scenarios/cambridge-cafe-01/tasks/cafe-01-choice/submit",
            json={"answer": "a", "submission_id": "auth-owner-learning-0001"},
            headers=owner_headers,
        )
        assert submitted.status_code == 200
        lookup = client.post(
            "/api/learning/words/lookup",
            json={"word": "window", "context": "A private learning context."},
            headers=owner_headers,
        )
        assert lookup.status_code == 200

        # User B must not see User A's evidence or vocabulary history.
        other_overview = client.get("/api/learning/overview", headers=other_headers)
        assert other_overview.status_code == 200
        assert other_overview.json()["evidence"] == []
        assert other_overview.json()["total_attempts"] == 0

        other_review = client.get("/api/learning/review", headers=other_headers)
        assert other_review.status_code == 200
        assert other_review.json()["items"] == []
        assert other_review.json()["total_lookups"] == 0

        # Diagnostic results are also scoped to the authenticated account.
        assessment = client.get("/api/learning/diagnostic", headers=owner_headers).json()
        answers = {
            question["id"]: (
                question["options"][0]["id"]
                if question.get("options")
                else "I'd like a hot coffee, please."
            )
            for question in assessment["questions"]
        }
        saved = client.post(
            "/api/learning/diagnostic/submit",
            json=answers,
            headers=owner_headers,
        )
        assert saved.status_code == 200
        assert client.get("/api/learning/diagnostic/result", headers=owner_headers).json() is not None
        assert client.get("/api/learning/diagnostic/result", headers=other_headers).json() is None

def test_admin_deactivation_revokes_existing_learner_session_and_blocks_login():
    username = "deactivatecheck"
    password = "DeactivatePass123!"
    existing = storage.find_user(username)
    if existing is None:
        learner = storage.save_user({
            "username": username,
            "password_hash": hash_password(password),
            "role": "learner",
            "is_active": True,
        })
    else:
        learner = storage.update_user(existing["id"], password_hash=hash_password(password), role="learner", is_active=True)

    with TestClient(app) as client:
        owner_login = client.post(
            "/api/auth/login",
            json={"username": "Leon", "password": "TestPass123!"},
        )
        owner_headers = {"Authorization": "Bearer " + owner_login.json()["access_token"]}
        learner_login = client.post(
            "/api/auth/login",
            json={"username": username, "password": password},
        )
        learner_headers = {"Authorization": "Bearer " + learner_login.json()["access_token"]}
        assert client.get("/api/auth/me", headers=learner_headers).status_code == 200

        disabled = client.patch(
            f"/api/admin/users/{learner['id']}/status?active=false",
            headers=owner_headers,
        )
        assert disabled.status_code == 200
        assert client.get("/api/auth/me", headers=learner_headers).status_code == 401
        assert client.post(
            "/api/auth/login",
            json={"username": username, "password": password},
        ).status_code == 401


def test_session_store_keeps_only_a_hash_of_the_bearer_token():
    username = "tokenhashcheck"
    password = "TokenHashPass123!"
    if storage.find_user(username) is None:
        storage.save_user({
            "username": username,
            "password_hash": hash_password(password),
            "role": "learner",
            "is_active": True,
        })
    with TestClient(app) as client:
        login = client.post(
            "/api/auth/login",
            json={"username": username, "password": password},
        )
        assert login.status_code == 200
        token = login.json()["access_token"]
        raw_store = Path(storage.store_path()).read_text(encoding="utf-8")
        assert token not in raw_store
        assert "token_hash" in raw_store

def test_regular_admin_cannot_manage_accounts_or_change_roles():
    username = "limitedadmin"
    password = "LimitedAdminPass123!"
    existing = storage.find_user(username)
    if existing is None:
        admin = storage.save_user({
            "username": username,
            "password_hash": hash_password(password),
            "role": "admin",
            "is_active": True,
        })
    else:
        admin = storage.update_user(existing["id"], password_hash=hash_password(password), role="admin", is_active=True)

    with TestClient(app) as client:
        login = client.post(
            "/api/auth/login",
            json={"username": username, "password": password},
        )
        headers = {"Authorization": "Bearer " + login.json()["access_token"]}
        assert client.get("/api/admin/users", headers=headers).status_code == 403
        assert client.post(
            "/api/admin/users",
            json={"username": "createdbyadmin", "password": "CreatedByAdmin123!", "role": "learner"},
            headers=headers,
        ).status_code == 403
        assert client.patch(
            f"/api/admin/users/{admin['id']}/role?role=learner",
            headers=headers,
        ).status_code == 403
        assert client.patch(
            f"/api/admin/users/{admin['id']}/status?active=false",
            headers=headers,
        ).status_code == 403


def test_bearer_authorization_header_is_parsed_strictly_and_scheme_is_case_insensitive():
    with TestClient(app) as client:
        for value in ("", "Basic abc", "Bearer", "Bearer ", "Bearer one two", "Bearer\t"):
            response = client.get("/api/auth/me", headers={"Authorization": value})
            assert response.status_code == 401

        # A syntactically valid but unknown token must still be rejected.
        invalid = client.get("/api/auth/me", headers={"Authorization": "bEaReR invalid-token"})
        assert invalid.status_code == 401


def test_expired_session_is_rejected_and_removed_from_store():
    username = "expiredsession"
    password = "ExpiredSession123!"
    existing = storage.find_user(username)
    if existing is None:
        user = storage.save_user({
            "username": username,
            "password_hash": hash_password(password),
            "role": "learner",
            "is_active": True,
        })
    else:
        user = storage.update_user(
            existing["id"],
            password_hash=hash_password(password),
            role="learner",
            is_active=True,
        )

    token = storage.create_session(user["id"])
    digest = __import__("hashlib").sha256(token.encode("utf-8")).hexdigest()
    with storage._LOCK:
        data = storage._read()
        session = next(item for item in data["sessions"] if item["token_hash"] == digest)
        session["expires_at"] = "2000-01-01T00:00:00+00:00"
        storage._write(data)

    assert storage.resolve_session(token) is None
    with storage._LOCK:
        data = storage._read()
    assert all(item["token_hash"] != digest for item in data["sessions"])


def test_logout_is_safe_when_token_is_already_revoked():
    with TestClient(app) as client:
        login = client.post("/api/auth/login", json={
            "username": "Leon",
            "password": "TestPass123!",
        })
        token = login.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        assert client.post("/api/auth/logout", headers=headers).status_code == 200
        # Repeating logout is intentionally idempotent.
        assert client.post("/api/auth/logout", headers=headers).status_code == 200
        assert client.get("/api/auth/me", headers=headers).status_code == 401


def test_logout_uses_the_same_strict_bearer_header_validation():
    with TestClient(app) as client:
        for value in ("Basic abc", "Bearer", "Bearer one two"):
            response = client.post("/api/auth/logout", headers={"Authorization": value})
            assert response.status_code == 401


def test_bearer_scheme_is_case_insensitive_with_a_valid_session():
    with TestClient(app) as client:
        login = client.post("/api/auth/login", json={
            "username": "Leon",
            "password": "TestPass123!",
        })
        assert login.status_code == 200
        token = login.json()["access_token"]
        response = client.get("/api/auth/me", headers={"Authorization": f"bEaReR {token}"})
        assert response.status_code == 200
        assert response.json()["username"] == "Leon"


def test_login_throttles_repeated_failures_and_resets_after_success():
    from app.auth import service as auth_service

    with auth_service._LOGIN_FAILURES_LOCK:
        auth_service._LOGIN_FAILURES.clear()

    client_key = "testclient"
    with TestClient(app) as client:
        auth_service._record_login_failure(client_key)
        auth_service._record_login_failure(client_key)
        success = client.post("/api/auth/login", json={
            "username": "Leon",
            "password": "TestPass123!",
        })
        assert success.status_code == 200
        assert not auth_service._login_is_limited(client_key)
        auth_service._clear_login_failures(client_key)

        for _ in range(auth_service._LOGIN_MAX_FAILURES):
            failed = client.post("/api/auth/login", json={
                "username": "Leon",
                "password": "DefinitelyWrong123!",
            })
            assert failed.status_code == 401

        limited = client.post("/api/auth/login", json={
            "username": "Leon",
            "password": "TestPass123!",
        })
        assert limited.status_code == 429

    with auth_service._LOGIN_FAILURES_LOCK:
        auth_service._LOGIN_FAILURES.clear()




def test_permanent_gender_identity_maps_to_story_protagonist_and_cannot_be_changed():
    with TestClient(app) as client:
        login = client.post("/api/auth/login", json={"username": "Leon", "password": "TestPass123!"})
        headers = {"Authorization": "Bearer " + login.json()["access_token"]}
        assert client.get("/api/profile/identity", headers=headers).json() is None
        missing_confirmation = client.put(
            "/api/profile/identity",
            json={"gender": "male", "confirmed": False},
            headers=headers,
        )
        assert missing_confirmation.status_code == 422
        saved = client.put(
            "/api/profile/identity",
            json={"gender": "male", "confirmed": True},
            headers=headers,
        )
        assert saved.status_code == 200
        assert saved.json()["gender"] == "male"
        assert saved.json()["protagonist"] == "leon"
        assert saved.json()["companion"] == "emma"
        rejected = client.put(
            "/api/profile/identity",
            json={"gender": "female", "confirmed": True},
            headers=headers,
        )
        assert rejected.status_code == 409
        assert client.get("/api/profile/identity", headers=headers).json()["gender"] == "male"


def test_female_identity_maps_to_emma_and_preferences_cannot_override_identity():
    with TestClient(app) as client:
        registered = client.post(
            "/api/auth/register",
            json={"username": "identityfemale", "password": "IdentityFemale123!"},
        )
        login = client.post(
            "/api/auth/login",
            json={"username": "identityfemale", "password": "IdentityFemale123!"},
        )
        headers = {"Authorization": "Bearer " + login.json()["access_token"]}
        saved = client.put(
            "/api/profile/identity",
            json={"gender": "female", "confirmed": True},
            headers=headers,
        )
        assert saved.status_code == 200
        assert saved.json()["protagonist"] == "emma"
        assert saved.json()["companion"] == "leon"
        rejected = client.put(
            "/api/profile/preferences",
            json={"story_protagonist": "leon"},
            headers=headers,
        )
        assert rejected.status_code == 422
        assert client.get("/api/profile/identity", headers=headers).json()["protagonist"] == "emma"



def test_authentication_preserves_all_existing_account_and_learning_data():
    """Login/logout may change sessions, but must not rewrite learner-owned data."""
    before = storage._read()
    before_without_sessions = {key: value for key, value in before.items() if key != "sessions"}

    with TestClient(app) as client:
        login = client.post(
            "/api/auth/login",
            json={"username": "Leon", "password": "TestPass123!"},
        )
        assert login.status_code == 200
        token = login.json()["access_token"]

        after_login = storage._read()
        assert {key: value for key, value in after_login.items() if key != "sessions"} == before_without_sessions
        owner_before = next(item for item in before["users"] if item["username"].casefold() == "leon")
        owner_after = next(item for item in after_login["users"] if item["username"].casefold() == "leon")
        assert owner_after["id"] == owner_before["id"]
        assert owner_after["password_hash"] == owner_before["password_hash"]

        logout = client.post(
            "/api/auth/logout",
            headers={"Authorization": "Bearer " + token},
        )
        assert logout.status_code == 200

    after_logout = storage._read()
    assert {key: value for key, value in after_logout.items() if key != "sessions"} == before_without_sessions



def test_super_admin_can_revoke_all_sessions_for_an_ordinary_user_only():
    username = "adminrevokesessions"
    password = "AdminRevokeSessions123!"
    existing = storage.find_user(username)
    if existing is None:
        learner = storage.save_user({
            "username": username,
            "password_hash": hash_password(password),
            "role": "learner",
            "is_active": True,
        })
    else:
        learner = storage.update_user(
            existing["id"],
            password_hash=hash_password(password),
            role="learner",
            is_active=True,
        )

    with TestClient(app) as client:
        owner_login = client.post(
            "/api/auth/login",
            json={"username": "Leon", "password": "TestPass123!"},
        )
        owner_headers = {"Authorization": "Bearer " + owner_login.json()["access_token"]}
        learner_login = client.post(
            "/api/auth/login",
            json={"username": username, "password": password},
        )
        learner_headers = {"Authorization": "Bearer " + learner_login.json()["access_token"]}
        assert client.get("/api/auth/me", headers=learner_headers).status_code == 200

        forbidden = client.post(
            f"/api/admin/users/{learner['id']}/revoke-sessions",
            headers=learner_headers,
        )
        assert forbidden.status_code == 403

        revoked = client.post(
            f"/api/admin/users/{learner['id']}/revoke-sessions",
            headers=owner_headers,
        )
        assert revoked.status_code == 200
        assert client.get("/api/auth/me", headers=learner_headers).status_code == 401

def test_super_admin_can_reset_ordinary_user_password_and_health_advertises_route():
    username = "adminresetpw"
    old_password = "OldResetPass123!"
    new_password = "NewResetPass456!"
    existing = storage.find_user(username)
    if existing is None:
        learner = storage.save_user({
            "username": username,
            "password_hash": hash_password(old_password),
            "role": "learner",
            "is_active": True,
        })
    else:
        learner = storage.update_user(
            existing["id"],
            password_hash=hash_password(old_password),
            role="learner",
            is_active=True,
        )

    with TestClient(app) as client:
        health = client.get("/api/health")
        assert health.status_code == 200
        assert "/api/admin/users/{user_id}/reset-password" in health.json()["required_routes"]

        owner_login = client.post(
            "/api/auth/login",
            json={"username": "Leon", "password": "TestPass123!"},
        )
        owner_headers = {"Authorization": "Bearer " + owner_login.json()["access_token"]}

        learner_login = client.post(
            "/api/auth/login",
            json={"username": username, "password": old_password},
        )
        learner_headers = {"Authorization": "Bearer " + learner_login.json()["access_token"]}

        forbidden = client.post(
            f"/api/admin/users/{learner['id']}/reset-password",
            json={"new_password": new_password},
            headers=learner_headers,
        )
        assert forbidden.status_code == 403

        reset = client.post(
            f"/api/admin/users/{learner['id']}/reset-password",
            json={"new_password": new_password},
            headers=owner_headers,
        )
        assert reset.status_code == 200
        assert client.get("/api/auth/me", headers=learner_headers).status_code == 401

        old_login = client.post(
            "/api/auth/login",
            json={"username": username, "password": old_password},
        )
        assert old_login.status_code == 401
        new_login = client.post(
            "/api/auth/login",
            json={"username": username, "password": new_password},
        )
        assert new_login.status_code == 200



def test_super_admin_can_change_ordinary_user_gender_until_identity_is_confirmed():
    username = "admingendercheck"
    password = "AdminGenderCheck123!"
    existing = storage.find_user(username)
    if existing is None:
        learner = storage.save_user({
            "username": username,
            "password_hash": hash_password(password),
            "role": "learner",
            "is_active": True,
        })
    else:
        learner = storage.update_user(
            existing["id"],
            password_hash=hash_password(password),
            role="learner",
            is_active=True,
            profile_gender=None,
            story_identity_confirmed=False,
            story_protagonist=None,
        )

    with TestClient(app) as client:
        owner_login = client.post(
            "/api/auth/login",
            json={"username": "Leon", "password": "TestPass123!"},
        )
        owner_headers = {"Authorization": "Bearer " + owner_login.json()["access_token"]}
        learner_login = client.post(
            "/api/auth/login",
            json={"username": username, "password": password},
        )
        learner_headers = {"Authorization": "Bearer " + learner_login.json()["access_token"]}

        changed = client.patch(
            f"/api/admin/users/{learner['id']}/gender",
            json={"gender": "female"},
            headers=owner_headers,
        )
        assert changed.status_code == 200
        assert changed.json()["profile_gender"] == "female"
        assert changed.json()["story_identity_confirmed"] is False

        confirmed = client.put(
            "/api/profile/identity",
            json={"gender": "female", "confirmed": True},
            headers=learner_headers,
        )
        assert confirmed.status_code == 200
        locked = client.patch(
            f"/api/admin/users/{learner['id']}/gender",
            json={"gender": "male"},
            headers=owner_headers,
        )
        assert locked.status_code == 400
        assert client.get("/api/admin/users", headers=owner_headers).json()
        current = next(item for item in client.get("/api/admin/users", headers=owner_headers).json() if item["id"] == learner["id"])
        assert current["profile_gender"] == "female"
        assert current["story_identity_confirmed"] is True


def test_super_admin_can_delete_ordinary_account_but_cannot_delete_owner():
    username = "admindeletecheck"
    password = "AdminDeleteCheck123!"
    existing = storage.find_user(username)
    if existing is None:
        learner = storage.save_user({
            "username": username,
            "password_hash": hash_password(password),
            "role": "learner",
            "is_active": True,
        })
    else:
        learner = storage.update_user(
            existing["id"],
            password_hash=hash_password(password),
            role="learner",
            is_active=True,
        )

    with TestClient(app) as client:
        owner_login = client.post(
            "/api/auth/login",
            json={"username": "Leon", "password": "TestPass123!"},
        )
        owner_headers = {"Authorization": "Bearer " + owner_login.json()["access_token"]}
        learner_login = client.post(
            "/api/auth/login",
            json={"username": username, "password": password},
        )
        learner_headers = {"Authorization": "Bearer " + learner_login.json()["access_token"]}

        owner = storage.find_user("Leon")
        protected = client.delete(
            f"/api/admin/users/{owner['id']}",
            headers=owner_headers,
        )
        assert protected.status_code == 400
        deleted = client.delete(
            f"/api/admin/users/{learner['id']}",
            headers=owner_headers,
        )
        assert deleted.status_code == 200
        assert storage.find_user(username) is None
        assert client.get("/api/auth/me", headers=learner_headers).status_code == 401


def test_each_homepage_scenario_api_returns_the_requested_scenario():
    expected = {
        "cambridge-library-01": ("在学院图书馆", "library-01-find"),
        "cambridge-cafe-01": ("在剑桥咖啡馆", "cafe-01-choice"),
        "cambridge-classroom-01": ("在学院教室", "classroom-01-ready"),
        "cambridge-campus-01": ("漫步剑桥校园", "campus-01-directions"),
    }
    with TestClient(app) as client:
        login = client.post("/api/auth/login", json={"username": "Leon", "password": "TestPass123!"})
        headers = {"Authorization": "Bearer " + login.json()["access_token"]}
        for requested_id, (expected_title, first_task_id) in expected.items():
            response = client.get(
                "/api/learning/scenarios/today",
                params={"scenario_id": requested_id},
                headers=headers,
            )
            assert response.status_code == 200, response.text
            scenario = response.json()
            assert scenario["id"] == requested_id
            assert scenario["title"] == expected_title
            assert scenario["tasks"][0]["id"] == first_task_id
            assert len(scenario["tasks"]) == len(scenario["dialogues"])
            assert scenario["tasks"][0]["id"].startswith({
                "cambridge-library-01": "library-",
                "cambridge-cafe-01": "cafe-",
                "cambridge-classroom-01": "classroom-",
                "cambridge-campus-01": "campus-",
            }[requested_id])


def test_vocabulary_lookup_api_returns_chinese_definition_and_records_context():
    with TestClient(app) as client:
        login = client.post("/api/auth/login", json={"username": "Leon", "password": "TestPass123!"})
        headers = {"Authorization": "Bearer " + login.json()["access_token"]}
        response = client.post(
            "/api/learning/words/lookup",
            json={"word": "classroom", "context": "We have today's lesson in the classroom."},
            headers=headers,
        )
        assert response.status_code == 200, response.text
        word = response.json()
        assert word["meaning"] and "教室" in word["meaning"]
        assert word["part_of_speech"] != "暂未收录"
        assert word["lookup_count"] >= 1
        assert word["added_to_review"] is True


def test_all_four_home_scene_entries_load_and_accept_a_valid_first_task():
    from app import learning

    with TestClient(app) as client:
        login = client.post("/api/auth/login", json={"username": "Leon", "password": "TestPass123!"})
        headers = {"Authorization": "Bearer " + login.json()["access_token"]}
        for scene_id in (
            "cambridge-library-01",
            "cambridge-cafe-01",
            "cambridge-classroom-01",
            "cambridge-campus-01",
        ):
            response = client.get(
                "/api/learning/scenarios/today",
                params={"scenario_id": scene_id},
                headers=headers,
            )
            assert response.status_code == 200
            payload = response.json()
            assert payload["id"] == scene_id
            assert payload["tasks"]
            assert len(payload["tasks"]) == len(payload["dialogues"])
            task = next(
                item for item in learning.find_scenario(scene_id)["tasks"]
                if item["kind"] != "spoken_response"
            )
            expected = (task.get("accepted_answers") or [task.get("answer")])[0]
            submitted = client.post(
                f"/api/learning/scenarios/{scene_id}/tasks/{task['id']}/submit",
                json={"answer": expected, "submission_id": f"auth-scene-{scene_id}-first-task"},
                headers=headers,
            )
            assert submitted.status_code == 200
            assert submitted.json()["correct"] is True


def test_each_account_can_have_only_one_active_device_session():
    storage.save_user({
        "username": "singledevices",
        "password_hash": hash_password("SingleDevice123!"),
        "role": "learner",
        "is_active": True,
    })

    with TestClient(app) as client:
        owner_login = client.post("/api/auth/login", json={
            "username": "Leon",
            "password": "TestPass123!",
        })
        owner_token = owner_login.json()["access_token"]

        first_login = client.post("/api/auth/login", json={
            "username": "singledevices",
            "password": "SingleDevice123!",
        })
        first_token = first_login.json()["access_token"]
        assert client.get(
            "/api/auth/me",
            headers={"Authorization": "Bearer " + first_token},
        ).status_code == 200

        second_login = client.post("/api/auth/login", json={
            "username": "singledevices",
            "password": "SingleDevice123!",
        })
        assert second_login.status_code == 200
        second_token = second_login.json()["access_token"]

        # The new login replaces the old device session for this account.
        assert client.get(
            "/api/auth/me",
            headers={"Authorization": "Bearer " + first_token},
        ).status_code == 401
        assert client.get(
            "/api/auth/me",
            headers={"Authorization": "Bearer " + second_token},
        ).status_code == 200

        # Session limits are per account, not global.
        assert client.get(
            "/api/auth/me",
            headers={"Authorization": "Bearer " + owner_token},
        ).status_code == 200


def test_existing_multiple_sessions_are_normalized_to_the_newest_one():
    import hashlib
    from datetime import datetime, timedelta, timezone

    user = storage.find_user("Leon")
    older_token = "legacy-device-session-older"
    newest_token = "legacy-device-session-newest"
    expiry = (datetime.now(timezone.utc) + timedelta(hours=1)).isoformat()
    with storage._LOCK:
        data = storage._read()
        data["sessions"] = [
            item for item in data["sessions"] if item["user_id"] != user["id"]
        ]
        data["sessions"].extend([
            {
                "user_id": user["id"],
                "token_hash": hashlib.sha256(older_token.encode("utf-8")).hexdigest(),
                "expires_at": expiry,
            },
            {
                "user_id": user["id"],
                "token_hash": hashlib.sha256(newest_token.encode("utf-8")).hexdigest(),
                "expires_at": expiry,
            },
        ])
        storage._write(data)

    assert storage.resolve_session(older_token) is None
    assert storage.resolve_session(newest_token)["id"] == user["id"]
    with storage._LOCK:
        remaining = [
            item for item in storage._read()["sessions"]
            if item["user_id"] == user["id"]
        ]
    assert len(remaining) == 1
    assert remaining[0]["token_hash"] == hashlib.sha256(newest_token.encode("utf-8")).hexdigest()
