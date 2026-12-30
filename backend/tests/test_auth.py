import os
import tempfile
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
