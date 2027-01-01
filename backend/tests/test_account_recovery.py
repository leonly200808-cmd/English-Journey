from fastapi.testclient import TestClient

from app import storage
from app.main import app
from app.security import hash_password, verify_password


def test_public_registration_creates_account_that_can_log_in(tmp_path, monkeypatch):
    monkeypatch.setattr(storage, "_STORE_PATH", tmp_path / "users.json")

    with TestClient(app) as client:
        registered = client.post(
            "/api/auth/register",
            json={"username": "newlearner", "password": "LearnerPass123!"},
        )
        assert registered.status_code == 201
        assert registered.json()["username"] == "newlearner"
        assert registered.json()["role"] == "learner"

        login = client.post(
            "/api/auth/login",
            json={"username": "newlearner", "password": "LearnerPass123!"},
        )
        assert login.status_code == 200
        assert login.json()["user"]["username"] == "newlearner"
        assert login.json()["access_token"]


def test_public_registration_rejects_duplicate_without_changing_password(tmp_path, monkeypatch):
    monkeypatch.setattr(storage, "_STORE_PATH", tmp_path / "users.json")
    original_hash = hash_password("OriginalPass123!")
    storage.save_user({
        "username": "existinglearner",
        "password_hash": original_hash,
        "role": "learner",
        "is_active": True,
    })

    with TestClient(app) as client:
        duplicate = client.post(
            "/api/auth/register",
            json={"username": "ExistingLearner", "password": "AnotherPass123!"},
        )
        assert duplicate.status_code == 409

    existing = storage.find_user("existinglearner")
    assert existing is not None
    assert existing["password_hash"] == original_hash
    assert verify_password("OriginalPass123!", existing["password_hash"])


def test_legacy_owner_provisioning_never_resets_password_or_revokes_sessions(tmp_path, monkeypatch):
    monkeypatch.setattr(storage, "_STORE_PATH", tmp_path / "users.json")
    original_hash = hash_password("OriginalOwnerPass123!")
    owner = storage.create_owner_once(original_hash)
    token = storage.create_session(owner["id"])

    # Older setup code may still call this helper with a newly generated hash.
    returned = storage.provision_owner(hash_password("UnexpectedResetPass123!"))

    persisted = storage.find_user("Leon")
    assert returned["id"] == owner["id"]
    assert persisted is not None
    assert persisted["password_hash"] == original_hash
    assert verify_password("OriginalOwnerPass123!", persisted["password_hash"])
    assert not verify_password("UnexpectedResetPass123!", persisted["password_hash"])
    assert storage.resolve_session(token) is not None


def test_login_reports_storage_failure_instead_of_invalid_password(monkeypatch):
    def fail_read(_username):
        raise RuntimeError("test-only storage read failure")

    monkeypatch.setattr(storage, "find_user", fail_read)
    with TestClient(app) as client:
        response = client.post(
            "/api/auth/login",
            json={"username": "Leon", "password": "NotThePassword123!"},
        )
    assert response.status_code == 503
    assert "账号数据暂时无法读取" in response.json()["detail"]


def test_registration_reports_storage_failure_instead_of_generic_failure(monkeypatch):
    def fail_write(_username, _password_hash):
        raise OSError("test-only storage write failure")

    monkeypatch.setattr(storage, "register_learner", fail_write)
    with TestClient(app) as client:
        response = client.post(
            "/api/auth/register",
            json={"username": "newlearner", "password": "LearnerPass123!"},
        )
    assert response.status_code == 503
    assert "账号数据暂时无法保存" in response.json()["detail"]



def test_failed_logins_for_another_username_do_not_lock_out_leon(tmp_path, monkeypatch):
    monkeypatch.setattr(storage, "_STORE_PATH", tmp_path / "users.json")
    storage.create_owner_once(hash_password("TestPass123!"))
    with TestClient(app) as client:
        for _ in range(8):
            response = client.post(
                "/api/auth/login",
                json={"username": "unrelated-invalid-account", "password": "WrongPassword123!"},
            )
            assert response.status_code == 401

        owner_login = client.post(
            "/api/auth/login",
            json={"username": "Leon", "password": "TestPass123!"},
        )
        assert owner_login.status_code == 200


def test_health_exposes_api_fingerprint_for_stale_backend_detection(tmp_path, monkeypatch):
    monkeypatch.setattr(storage, "_STORE_PATH", tmp_path / "users.json")
    with TestClient(app) as client:
        response = client.get("/api/health")
    assert response.status_code == 200
    body = response.json()
    assert body["api_fingerprint"] == "english-journey-api-0.4.0-auth-core-v1"
    assert "/api/auth/register" in body["required_routes"]
    assert "/_local/account-store" in body["required_routes"]
    assert "/api/auth/change-password" in body["required_routes"]
    assert body["account_store"] == "ready"


def test_local_account_store_endpoint_is_loopback_only(tmp_path, monkeypatch):
    active_store = tmp_path / "private" / "users.json"
    monkeypatch.setattr(storage, "_STORE_PATH", active_store)

    with TestClient(app, client=("127.0.0.1", 50000)) as local_client:
        local = local_client.get("/_local/account-store")
    assert local.status_code == 200
    assert local.json()["account_store_path"] == str(active_store)
    assert local.json()["account_store_fingerprint"] == storage.store_path_fingerprint()

    with TestClient(app, client=("192.168.1.20", 50000)) as network_client:
        network = network_client.get("/_local/account-store")
    assert network.status_code == 403

    # The regular health route never exposes the filesystem path, even locally.
    with TestClient(app, client=("127.0.0.1", 50000)) as local_client:
        health = local_client.get("/api/health")
    assert health.status_code == 200
    assert "account_store_path" not in health.json()



def test_login_accepts_case_and_whitespace_normalized_owner_name(tmp_path, monkeypatch):
    monkeypatch.setattr(storage, "_STORE_PATH", tmp_path / "users.json")
    storage.create_owner_once(hash_password("NormalizedOwnerPass123!"))
    with TestClient(app) as client:
        response = client.post(
            "/api/auth/login",
            json={"username": "  lEoN  ", "password": "NormalizedOwnerPass123!"},
        )
    assert response.status_code == 200
    assert response.json()["user"]["username"] == "Leon"


def test_login_logs_rejection_reason_without_credentials(tmp_path, monkeypatch, caplog):
    import logging

    monkeypatch.setattr(storage, "_STORE_PATH", tmp_path / "users.json")
    storage.create_owner_once(hash_password("CorrectOwnerPass123!"))
    caplog.set_level(logging.INFO, logger="english_journey.auth")

    with TestClient(app) as client:
        response = client.post(
            "/api/auth/login",
            json={"username": "Leon", "password": "WrongOwnerPass123!"},
        )

    assert response.status_code == 401
    assert "auth_login_rejected" in caplog.text
    assert "reason=password_mismatch" in caplog.text
    assert "WrongOwnerPass123!" not in caplog.text
    assert "Leon" not in caplog.text


def test_malformed_password_hash_is_logged_as_a_distinct_failure(tmp_path, monkeypatch, caplog):
    import logging

    monkeypatch.setattr(storage, "_STORE_PATH", tmp_path / "users.json")
    owner = storage.create_owner_once(hash_password("CorrectOwnerPass123!"))
    storage.update_user(owner["id"], password_hash="not-a-supported-password-hash")
    caplog.set_level(logging.INFO, logger="english_journey.auth")

    with TestClient(app) as client:
        response = client.post(
            "/api/auth/login",
            json={"username": "Leon", "password": "CorrectOwnerPass123!"},
        )

    assert response.status_code == 401
    assert "reason=password_hash_error" in caplog.text
    assert "not-a-supported-password-hash" not in caplog.text


def test_admin_account_creation_enforces_case_insensitive_uniqueness(tmp_path, monkeypatch):
    monkeypatch.setattr(storage, "_STORE_PATH", tmp_path / "users.json")
    storage.create_owner_once(hash_password("OwnerAdminPass123!"))
    with TestClient(app) as client:
        owner_login = client.post(
            "/api/auth/login",
            json={"username": "Leon", "password": "OwnerAdminPass123!"},
        )
        headers = {"Authorization": "Bearer " + owner_login.json()["access_token"]}
        first = client.post(
            "/api/admin/users",
            json={"username": "NewLearner", "password": "NewLearnerPass123!", "role": "learner"},
            headers=headers,
        )
        duplicate = client.post(
            "/api/admin/users",
            json={"username": "newlearner", "password": "AnotherLearnerPass123!", "role": "learner"},
            headers=headers,
        )
    assert first.status_code == 200
    assert duplicate.status_code == 409
    assert storage.find_user("NewLearner")["id"] == first.json()["id"]
