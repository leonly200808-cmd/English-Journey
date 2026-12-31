from fastapi.testclient import TestClient

from app import storage
from app.main import app
from app.security import hash_password, verify_password


def test_registration_creates_a_learner_account_that_can_log_in():
    with TestClient(app) as client:
        registered = client.post(
            "/api/auth/register",
            json={"username": "register-flow-check", "password": "RegisterPass123!"},
        )
        assert registered.status_code == 201
        assert registered.json()["username"] == "register-flow-check"
        assert registered.json()["role"] == "learner"

        login = client.post(
            "/api/auth/login",
            json={"username": "register-flow-check", "password": "RegisterPass123!"},
        )
        assert login.status_code == 200
        assert login.json()["user"]["username"] == "register-flow-check"


def test_failed_login_attempts_for_one_username_do_not_lock_other_accounts():
    if storage.find_user("Leon") is None:
        storage.create_owner_once(hash_password("TestPass123!"))
    with TestClient(app) as client:
        for _ in range(8):
            response = client.post(
                "/api/auth/login",
                json={"username": "invalid-account-for-lockout-test", "password": "WrongPassword123!"},
            )
            assert response.status_code == 401

        owner = client.post(
            "/api/auth/login",
            json={"username": "Leon", "password": "TestPass123!"},
        )
        assert owner.status_code == 200


def test_provision_owner_never_overwrites_existing_password_or_sessions(tmp_path, monkeypatch):
    monkeypatch.setattr(storage, "_STORE_PATH", tmp_path / "users.json")
    owner = storage.create_owner_once(hash_password("OriginalOwnerPass123!"))
    token = storage.create_session(owner["id"])

    import pytest
    with pytest.raises(ValueError, match="已经初始化"):
        storage.provision_owner(hash_password("ReplacementOwnerPass123!"))

    current = storage.find_user("Leon")
    assert verify_password("OriginalOwnerPass123!", current["password_hash"])
    assert not verify_password("ReplacementOwnerPass123!", current["password_hash"])
    assert storage.resolve_session(token)["username"] == "Leon"


def test_health_reports_auth_api_fingerprint_and_registration_route():
    with TestClient(app) as client:
        response = client.get("/api/health")
        assert response.status_code == 200
        body = response.json()
        assert body["api_fingerprint"] == "english-journey-api-0.3.0-registration-v1"
        assert "/api/auth/register" in body["required_routes"]
