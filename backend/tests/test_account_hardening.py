from fastapi.testclient import TestClient

from app import storage
from app.main import app
from app.security import hash_password


def _owner_headers(client: TestClient) -> dict[str, str]:
    login = client.post(
        "/api/auth/login",
        json={"username": "Leon", "password": "TestPass123!"},
    )
    assert login.status_code == 200
    return {"Authorization": "Bearer " + login.json()["access_token"]}


def test_admin_created_usernames_are_unique_case_insensitively():
    with TestClient(app) as client:
        headers = _owner_headers(client)
        first = client.post(
            "/api/admin/users",
            headers=headers,
            json={"username": "ManagedUser", "password": "ManagedPass123!", "role": "learner"},
        )
        assert first.status_code == 201
        duplicate = client.post(
            "/api/admin/users",
            headers=headers,
            json={"username": "manageduser", "password": "AnotherPass123!", "role": "learner"},
        )
        assert duplicate.status_code == 409
        assert storage.find_user("MANAGEDUSER")["username"] == "ManagedUser"


def test_failed_login_attempts_for_one_username_do_not_lock_out_other_users():
    with TestClient(app) as client:
        for _ in range(8):
            failed = client.post(
                "/api/auth/login",
                json={"username": "unrelated-invalid-account", "password": "WrongPassword123!"},
            )
            assert failed.status_code == 401
        owner = client.post(
            "/api/auth/login",
            json={"username": "Leon", "password": "TestPass123!"},
        )
        assert owner.status_code == 200


def test_admin_account_creation_cannot_claim_reserved_owner_name():
    with TestClient(app) as client:
        headers = _owner_headers(client)
        response = client.post(
            "/api/admin/users",
            headers=headers,
            json={"username": "lEoN", "password": "AnotherPass123!", "role": "admin"},
        )
        assert response.status_code == 400
        assert storage.find_user("Leon")["role"] == "super_admin"


def test_inactive_account_sessions_are_rejected():
    username = "inactive-session-check"
    existing = storage.find_user(username)
    if existing is None:
        storage.save_user({
            "username": username,
            "password_hash": hash_password("InactivePass123!"),
            "role": "learner",
            "is_active": True,
        })
    with TestClient(app) as client:
        login = client.post(
            "/api/auth/login",
            json={"username": username, "password": "InactivePass123!"},
        )
        assert login.status_code == 200
        token = login.json()["access_token"]
        storage.update_user(storage.find_user(username)["id"], is_active=False)
        response = client.get(
            "/api/auth/me",
            headers={"Authorization": "Bearer " + token},
        )
        assert response.status_code == 401
