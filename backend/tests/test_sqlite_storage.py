import json
import sqlite3
from pathlib import Path

from app import storage


def test_legacy_json_import_is_complete_and_non_destructive(tmp_path, monkeypatch):
    legacy = tmp_path / "legacy-users.json"
    database = tmp_path / "accounts.sqlite3"
    source = {
        "next_user_id": 8,
        "users": [{"id": 7, "username": "Leon", "password_hash": "argon2-hash", "role": "super_admin", "is_active": True}],
        "sessions": [{"user_id": 7, "token_hash": "hashed-token", "expires_at": "2099-01-01T00:00:00+00:00"}],
        "learning_evidence": [{"id": 12, "user_id": 7, "scenario_id": "cafe", "task_id": "one"}],
        "diagnostic_results": [{"user_id": 7, "score": 4}],
        "vocabulary_lookups": [{"id": 9, "user_id": 7, "word": "hello", "context": "greeting", "lookup_count": 1}],
        "user_preferences": [{"user_id": 7, "daily_goal_minutes": 45}],
    }
    original = json.dumps(source, ensure_ascii=False, indent=2) + "\n"
    legacy.write_text(original, encoding="utf-8")
    monkeypatch.setattr(storage, "_LEGACY_PATH", legacy)
    monkeypatch.setattr(storage, "_DATABASE_PATH", database)

    storage._initialize()
    imported = storage._read()

    assert imported == source
    assert legacy.read_text(encoding="utf-8") == original
    with sqlite3.connect(database) as db:
        assert db.execute("PRAGMA integrity_check").fetchone()[0] == "ok"
        assert db.execute("SELECT id, username_key FROM users").fetchall() == [(7, "leon")]
        assert db.execute("SELECT user_id FROM sessions").fetchall() == [(7,)]
        assert db.execute("SELECT user_id FROM learning_evidence").fetchall() == [(7,)]


def test_sqlite_database_contains_no_plaintext_session_token(tmp_path, monkeypatch):
    monkeypatch.setattr(storage, "_LEGACY_PATH", tmp_path / "missing.json")
    monkeypatch.setattr(storage, "_DATABASE_PATH", tmp_path / "accounts.sqlite3")
    storage._initialize()
    storage.save_user({"username": "session-user", "password_hash": "hash", "role": "learner", "is_active": True})
    token = storage.create_session(1)
    digest = __import__("hashlib").sha256(token.encode()).hexdigest()
    with sqlite3.connect(storage.store_path()) as db:
        rows = db.execute("SELECT token_hash FROM sessions").fetchall()
    assert (digest,) in rows
    assert all(row[0] != token for row in rows)
