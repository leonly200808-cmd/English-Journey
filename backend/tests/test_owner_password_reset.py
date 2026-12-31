import json
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

# reset_owner_password.py is an executable helper in backend/, not an
# installed package module. Ensure its containing directory is importable
# regardless of pytest's import mode or the current working directory.
BACKEND_ROOT = Path(__file__).resolve().parents[1]
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

from app import storage
from app.main import app
from app.security import hash_password, verify_password
from reset_owner_password import reset_owner_password


def test_password_reset_uses_active_store_and_preserves_everything_else(tmp_path, monkeypatch):
    active_store = tmp_path / "configured-store" / "users.json"
    monkeypatch.setattr(storage, "_STORE_PATH", active_store)

    owner = storage.create_owner_once(hash_password("OldOwnerPass123!"))
    storage.save_user({
        "username": "Emma",
        "password_hash": hash_password("EmmaOriginalPass123!"),
        "role": "learner",
        "is_active": True,
        "gender": "female",
    })
    with storage._LOCK:
        data = storage._read()
        data["learning_evidence"].append({
            "id": 1, "user_id": owner["id"], "task_id": "preserve-me"
        })
        data["sessions"].append({
            "user_id": owner["id"], "token_hash": "existing-session-hash",
            "expires_at": "2999-01-01T00:00:00+00:00",
        })
        storage._write(data)

    before = json.loads(active_store.read_text(encoding="utf-8"))
    backup = reset_owner_password("NewOwnerPass123!")
    after = json.loads(active_store.read_text(encoding="utf-8"))

    assert backup.is_file()
    assert json.loads(backup.read_text(encoding="utf-8")) == before
    assert active_store != tmp_path / "users.json"
    assert after["learning_evidence"] == before["learning_evidence"]
    assert after["sessions"] == before["sessions"]

    before_users = {user["username"]: user for user in before["users"]}
    after_users = {user["username"]: user for user in after["users"]}
    assert after_users["Leon"]["id"] == before_users["Leon"]["id"]
    assert after_users["Leon"]["role"] == "super_admin"
    assert after_users["Leon"]["is_active"] is True
    assert after_users["Leon"]["password_hash"] != before_users["Leon"]["password_hash"]
    assert verify_password("NewOwnerPass123!", after_users["Leon"]["password_hash"])
    assert after_users["Emma"] == before_users["Emma"]

    # Verify the real API login route accepts the newly persisted password.
    with TestClient(app) as client:
        login = client.post(
            "/api/auth/login",
            json={"username": "Leon", "password": "NewOwnerPass123!"},
        )
    assert login.status_code == 200
    assert login.json()["user"]["role"] == "super_admin"


def test_password_reset_refuses_ambiguous_or_missing_owner(tmp_path, monkeypatch):
    monkeypatch.setattr(storage, "_STORE_PATH", tmp_path / "users.json")
    storage.save_user({
        "username": "someone",
        "password_hash": hash_password("SomeonePass123!"),
        "role": "learner",
        "is_active": True,
    })
    with pytest.raises(RuntimeError, match="Leon"):
        reset_owner_password("NewOwnerPass123!")
    assert not list(tmp_path.glob("*.backup-*"))
