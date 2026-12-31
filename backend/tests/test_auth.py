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
    storage.provision_owner(hash_password("TestPass123!"))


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
        scenario = client.get("/api/learning/scenarios/today", headers=headers)
        assert scenario.status_code == 200
        assert len(scenario.json()["tasks"]) == 6
        task = scenario.json()["tasks"][0]
        assert "answer" not in task
        assert "feedback_zh" not in task
        submitted = client.post(
            "/api/learning/scenarios/cambridge-cafe-01/tasks/cafe-01-choice/submit",
            json={"answer": "a"}, headers=headers,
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
        assert personalized.json()["tasks"][0]["skill"] == "grammar"


def test_learning_overview_counts_unique_tasks_not_retries():
    with TestClient(app) as client:
        login = client.post("/api/auth/login", json={"username": "Leon", "password": "TestPass123!"})
        headers = {"Authorization": "Bearer " + login.json()["access_token"]}
        before = client.get("/api/learning/overview", headers=headers).json()
        endpoint = "/api/learning/scenarios/cambridge-cafe-01/tasks/cafe-05-grammar/submit"
        for answer in ("a", "b"):
            assert client.post(endpoint, json={"answer": answer}, headers=headers).status_code == 200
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


def test_daily_scenarios_rotate_after_completion():
    with TestClient(app) as client:
        login = client.post("/api/auth/login", json={"username": "Leon", "password": "TestPass123!"})
        headers = {"Authorization": "Bearer " + login.json()["access_token"]}
        first = client.get("/api/learning/scenarios/today", headers=headers).json()
        assert first["id"] == "cambridge-cafe-01"
        for task in first["tasks"]:
            response = client.post(
                f"/api/learning/scenarios/{first['id']}/tasks/{task['id']}/submit",
                json={"answer": "a"},
                headers=headers,
            )
            assert response.status_code == 200
        second = client.get("/api/learning/scenarios/today", headers=headers).json()
        assert second["id"] == "cambridge-library-01"
        for task in second["tasks"]:
            response = client.post(
                f"/api/learning/scenarios/{second['id']}/tasks/{task['id']}/submit",
                json={"answer": "I'd like to borrow this book, please." if task["kind"] == "short_text" else "a"},
                headers=headers,
            )
            assert response.status_code == 200
        third = client.get("/api/learning/scenarios/today", headers=headers).json()
        assert third["id"] == "cambridge-station-01"
        listening = next(task for task in third["tasks"] if task["skill"] == "listening")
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
            json={"answer": "a"},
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
    from app import main as main_module

    with main_module._LOGIN_FAILURES_LOCK:
        main_module._LOGIN_FAILURES.clear()

    client_key = "testclient"
    with TestClient(app) as client:
        main_module._record_login_failure(client_key)
        main_module._record_login_failure(client_key)
        success = client.post("/api/auth/login", json={
            "username": "Leon",
            "password": "TestPass123!",
        })
        assert success.status_code == 200
        assert not main_module._login_is_limited(client_key)
        main_module._clear_login_failures(client_key)

        for _ in range(main_module._LOGIN_MAX_FAILURES):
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

    with main_module._LOGIN_FAILURES_LOCK:
        main_module._LOGIN_FAILURES.clear()



def test_story_protagonist_is_saved_per_account_and_returned_in_preferences():
    with TestClient(app) as client:
        login = client.post("/api/auth/login", json={"username": "Leon", "password": "TestPass123!"})
        headers = {"Authorization": "Bearer " + login.json()["access_token"]}
        initial = client.get("/api/profile/preferences", headers=headers)
        assert initial.status_code == 200
        assert initial.json().get("story_protagonist") is None
        saved = client.put("/api/profile/preferences", json={"story_protagonist": "emma"}, headers=headers)
        assert saved.status_code == 200
        assert saved.json()["story_protagonist"] == "emma"
        refreshed = client.get("/api/profile/preferences", headers=headers)
        assert refreshed.json()["story_protagonist"] == "emma"


def test_story_protagonist_rejects_unknown_values():
    with TestClient(app) as client:
        login = client.post("/api/auth/login", json={"username": "Leon", "password": "TestPass123!"})
        headers = {"Authorization": "Bearer " + login.json()["access_token"]}
        response = client.put("/api/profile/preferences", json={"story_protagonist": "unknown"}, headers=headers)
        assert response.status_code == 422


def test_login_normalizes_username_case_and_surrounding_whitespace():
    with TestClient(app) as client:
        response = client.post("/api/auth/login", json={
            "username": "  lEoN  ",
            "password": "TestPass123!",
        })
        assert response.status_code == 200
        assert response.json()["user"]["role"] == "super_admin"


def test_storage_rejects_duplicate_usernames_even_through_admin_creation():
    with TestClient(app) as client:
        owner = client.post("/api/auth/login", json={
            "username": "Leon",
            "password": "TestPass123!",
        })
        headers = {"Authorization": "Bearer " + owner.json()["access_token"]}
        created = client.post("/api/admin/users", json={
            "username": "UniqueAdminUser",
            "password": "UniqueAdminPass123!",
            "role": "learner",
        }, headers=headers)
        assert created.status_code == 200
        duplicate = client.post("/api/admin/users", json={
            "username": "UNIQUEADMINUSER",
            "password": "OtherAdminPass123!",
            "role": "learner",
        }, headers=headers)
        assert duplicate.status_code == 409


def test_inactive_account_cannot_create_a_session():
    user = storage.find_user("deactivatecheck")
    assert user is not None
    storage.update_user(user["id"], is_active=False)
    with pytest.raises(ValueError):
        storage.create_session(user["id"])
    storage.update_user(user["id"], is_active=True)

def test_registration_route_is_present_in_the_running_app():
    # A browser GET must receive 405 (method not allowed), not 404.
    # This catches a stale or incorrectly imported ASGI app that omits registration.
    with TestClient(app) as client:
        response = client.get("/api/auth/register")
        assert response.status_code == 405
        assert "/api/auth/register" in client.get("/openapi.json").json()["paths"]


def test_super_admin_can_update_gender_and_delete_user_with_owned_data():
    created = storage.save_user({"username": "manageduser", "password_hash": hash_password("ManagedPass123!"), "role": "learner", "is_active": True})
    user_id = created["id"]
    storage.create_session(user_id)
    storage.append_learning_evidence({"user_id": user_id, "scenario_id": "test", "task_id": "task", "answer": "a", "correct": True})
    storage.save_diagnostic_result(user_id, {"score": 1})
    storage.append_vocabulary_lookup(user_id, "hello", "test context")
    storage.update_user_preferences(user_id, daily_goal_minutes=45)

    with TestClient(app) as client:
        login = client.post("/api/auth/login", json={"username": "Leon", "password": "TestPass123!"})
        headers = {"Authorization": "Bearer " + login.json()["access_token"]}
        changed = client.patch(f"/api/admin/users/{user_id}/gender", json={"gender": "female"}, headers=headers)
        assert changed.status_code == 200
        assert changed.json()["gender"] == "female"
        deleted = client.delete(f"/api/admin/users/{user_id}", headers=headers)
        assert deleted.status_code == 200
        assert deleted.json()["deleted_user_id"] == user_id

    assert storage.get_user(user_id) is None
    assert storage.resolve_session(storage.create_session(1)) is not None
    data = storage._read()
    assert all(item.get("user_id") != user_id for key in ("sessions", "learning_evidence", "diagnostic_results", "vocabulary_lookups", "user_preferences") for item in data[key])


def test_super_admin_account_cannot_be_deleted_or_gender_edited():
    with TestClient(app) as client:
        login = client.post("/api/auth/login", json={"username": "Leon", "password": "TestPass123!"})
        headers = {"Authorization": "Bearer " + login.json()["access_token"]}
        assert client.delete("/api/admin/users/1", headers=headers).status_code == 400
        assert client.patch("/api/admin/users/1/gender", json={"gender": "male"}, headers=headers).status_code == 400


def test_non_owner_cannot_delete_or_change_gender():
    created = storage.save_user({"username": "ordinaryuser", "password_hash": hash_password("OrdinaryPass123!"), "role": "learner", "is_active": True})
    with TestClient(app) as client:
        login = client.post("/api/auth/login", json={"username": "ordinaryuser", "password": "OrdinaryPass123!"})
        headers = {"Authorization": "Bearer " + login.json()["access_token"]}
        assert client.delete(f"/api/admin/users/{created['id']}", headers=headers).status_code == 403
        assert client.patch(f"/api/admin/users/{created['id']}/gender", json={"gender": "male"}, headers=headers).status_code == 403


def test_super_admin_can_create_both_account_roles_and_reset_password():
    with TestClient(app) as client:
        owner_login = client.post("/api/auth/login", json={"username": "Leon", "password": "TestPass123!"})
        owner_headers = {"Authorization": "Bearer " + owner_login.json()["access_token"]}
        learner = client.post("/api/admin/users", json={
            "username": "managedlearner", "password": "ManagedLearner123!", "role": "learner"
        }, headers=owner_headers)
        admin = client.post("/api/admin/users", json={
            "username": "managedadmin", "password": "ManagedAdmin123!", "role": "admin"
        }, headers=owner_headers)
        assert learner.status_code == 200
        assert learner.json()["role"] == "learner"
        assert admin.status_code == 200
        assert admin.json()["role"] == "admin"

        learner_login = client.post("/api/auth/login", json={"username": "managedlearner", "password": "ManagedLearner123!"})
        learner_headers = {"Authorization": "Bearer " + learner_login.json()["access_token"]}
        assert client.get("/api/auth/me", headers=learner_headers).status_code == 200

        reset = client.post(f"/api/admin/users/{learner.json()['id']}/reset-password", json={
            "new_password": "NewManagedPass123!"
        }, headers=owner_headers)
        assert reset.status_code == 200
        assert client.get("/api/auth/me", headers=learner_headers).status_code == 401
        assert client.post("/api/auth/login", json={"username": "managedlearner", "password": "ManagedLearner123!"}).status_code == 401
        assert client.post("/api/auth/login", json={"username": "managedlearner", "password": "NewManagedPass123!"}).status_code == 200


def test_non_owner_cannot_reset_password_and_owner_password_is_protected():
    managed = storage.save_user({
        "username": "resetguarduser", "password_hash": hash_password("ResetGuardPass123!"),
        "role": "learner", "is_active": True
    })
    with TestClient(app) as client:
        learner_login = client.post("/api/auth/login", json={"username": "resetguarduser", "password": "ResetGuardPass123!"})
        learner_headers = {"Authorization": "Bearer " + learner_login.json()["access_token"]}
        assert client.post(f"/api/admin/users/{managed['id']}/reset-password", json={
            "new_password": "AttemptedReset123!"
        }, headers=learner_headers).status_code == 403

        owner_login = client.post("/api/auth/login", json={"username": "Leon", "password": "TestPass123!"})
        owner_headers = {"Authorization": "Bearer " + owner_login.json()["access_token"]}
        assert client.post("/api/admin/users/1/reset-password", json={
            "new_password": "NeverChangeLeon123!"
        }, headers=owner_headers).status_code == 400
        assert client.post("/api/auth/login", json={"username": "Leon", "password": "TestPass123!"}).status_code == 200
