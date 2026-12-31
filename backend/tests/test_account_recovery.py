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

    # Older startup/setup code may still call this helper with a newly generated hash.
    returned = storage.provision_owner(hash_password("UnexpectedResetPass123!"))

    persisted = storage.find_user("Leon")
    assert returned["id"] == owner["id"]
    assert persisted is not None
    assert persisted["password_hash"] == original_hash
    assert verify_password("OriginalOwnerPass123!", persisted["password_hash"])
    assert not verify_password("UnexpectedResetPass123!", persisted["password_hash"])
    assert storage.resolve_session(token) is not None
