from fastapi.testclient import TestClient

from app import storage
from app.main import app


def test_health_reports_account_store_readiness_and_owner_status(tmp_path, monkeypatch):
    monkeypatch.setattr(storage, "_STORE_PATH", tmp_path / "users.json")
    with TestClient(app) as client:
        response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json()["account_store"] == "ready"
    assert response.json()["owner_initialized"] is False


def test_health_reports_unreadable_account_store_as_unavailable(monkeypatch):
    def fail_read():
        raise RuntimeError("test-only store read failure")

    monkeypatch.setattr(storage, "list_users", fail_read)
    with TestClient(app) as client:
        response = client.get("/api/health")
    assert response.status_code == 503
    assert "账号数据文件暂时无法读取" in response.json()["detail"]



def test_health_exposes_new_auth_core_fingerprint():
    with TestClient(app) as client:
        response = client.get("/api/health")
    assert response.status_code == 200
    body = response.json()
    assert body["api_version"] == "0.4.0"
    assert body["api_fingerprint"] == "english-journey-api-0.4.0-auth-core-v1"
    assert "/api/auth/login" in body["required_routes"]
    assert "/api/auth/me" in body["required_routes"]
