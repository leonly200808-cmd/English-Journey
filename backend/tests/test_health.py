from pathlib import Path

from fastapi.testclient import TestClient

from app import storage
from app.main import API_FINGERPRINT, app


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

    monkeypatch.setattr(storage, "_read", fail_read)
    with TestClient(app) as client:
        response = client.get("/api/health")
    assert response.status_code == 503
    assert "账号数据文件暂时无法读取" in response.json()["detail"]



def test_health_exposes_new_auth_core_fingerprint():
    with TestClient(app) as client:
        response = client.get("/api/health")
    assert response.status_code == 200
    body = response.json()
    assert body["api_version"] == "0.4.8"
    assert body["api_fingerprint"] == "english-journey-api-0.4.8-adaptive-growth-kokoro-v1-recording-proof-v6-reliable-pronunciation-evidence"
    assert "/api/auth/login" in body["required_routes"]
    assert "/api/auth/me" in body["required_routes"]
    assert "/api/admin/users/{user_id}/gender" in body["required_routes"]
    assert "/api/admin/users/{user_id}/reset-password" in body["required_routes"]
    assert "/api/learning/scenarios/today" in body["required_routes"]
    assert "/api/learning/growth" in body["required_routes"]
    assert "/api/learning/speech/synthesize" in body["required_routes"]
    assert "/api/learning/plan" in body["required_routes"]


def test_health_ignores_unrelated_incomplete_legacy_user_rows(tmp_path, monkeypatch):
    import json

    store_path = tmp_path / "users.json"
    store_path.write_text(json.dumps({
        "next_user_id": 2,
        "users": [
            {"id": 1, "username": "Leon", "role": "super_admin", "is_active": True},
            {"legacy_test_row": "incomplete"},
        ],
        "sessions": [],
    }), encoding="utf-8")
    monkeypatch.setattr(storage, "_STORE_PATH", store_path)
    with TestClient(app) as client:
        response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json()["account_store"] == "ready"
    assert response.json()["owner_initialized"] is True


def test_official_launcher_checks_the_same_api_fingerprint_as_backend():
    repository_root = Path(__file__).resolve().parents[2]
    launcher = repository_root / "scripts" / "start_english_journey.sh"
    source = launcher.read_text(encoding="utf-8")
    assert source.count(API_FINGERPRINT) == 2
    assert "adaptive-growth-kokoro-v1\"" not in source
