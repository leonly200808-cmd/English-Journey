import os
import tempfile
from pathlib import Path

_TEST_DIR = tempfile.TemporaryDirectory()
os.environ["DATABASE_URL"] = "sqlite:///" + str(Path(_TEST_DIR.name) / "auth-test.db")
os.environ["SESSION_HOURS"] = "1"

from fastapi.testclient import TestClient
from sqlalchemy import select

from app.database import SessionLocal, User, create_schema
from app.main import app
from app.security import hash_password

def setup_module():
    create_schema()
    db = SessionLocal()
    try:
        db.add(User(username="Leon", password_hash=hash_password("TestPass123!"), role="super_admin", is_active=True))
        db.commit()
    finally:
        db.close()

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
        admin_response = client.get("/api/admin/users", headers={"Authorization": "Bearer " + token})
        assert admin_response.status_code == 200

def test_non_owner_cannot_access_super_admin_api():
    db = SessionLocal()
    try:
        db.add(User(username="learner1", password_hash=hash_password("LearnerPass123!"), role="learner", is_active=True))
        db.commit()
    finally:
        db.close()
    with TestClient(app) as client:
        response = client.post("/api/auth/login", json={"username": "learner1", "password": "LearnerPass123!"})
        token = response.json()["access_token"]
        denied = client.get("/api/admin/users", headers={"Authorization": "Bearer " + token})
        assert denied.status_code == 403
