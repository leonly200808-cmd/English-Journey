from fastapi.testclient import TestClient

from app.main import app
from app.logging_config import configure_logging


def test_http_requests_are_logged_without_credentials(tmp_path):
    log_path = tmp_path / "logs" / "english_journey.log"
    configure_logging(log_path, console=False)
    secret_password = "NeverWriteThisPassword123!"
    try:
        with TestClient(app) as client:
            response = client.post(
                "/api/auth/login",
                json={"username": "unknown-test-user", "password": secret_password},
            )

        assert response.status_code == 401
        request_id = response.headers["X-Request-ID"]
        assert len(request_id) == 32
        log_content = log_path.read_text(encoding="utf-8")
        assert "method=POST" in log_content
        assert "path=/api/auth/login" in log_content
        assert "status=401" in log_content
        assert f"request_id={request_id}" in log_content
        assert secret_password not in log_content
        assert "unknown-test-user" not in log_content
        assert "Authorization" not in log_content
    finally:
        configure_logging()
