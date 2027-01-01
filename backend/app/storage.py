"""SQLite-backed application store with a one-time, non-destructive JSON importer.

All existing storage functions and JSON-shaped records are preserved so API/domain
code does not need to know which database engine is in use.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from contextlib import closing
import hashlib
import json
import os
from pathlib import Path
import secrets
import sqlite3
import threading
from typing import Any

def _resolve_legacy_path() -> Path:
    configured = os.getenv("USER_STORE_PATH")
    return Path(configured).expanduser() if configured else Path(__file__).resolve().parents[1] / "data" / "users.json"

def _resolve_database_path() -> Path:
    configured = os.getenv("USER_DATABASE_PATH")
    if configured:
        return Path(configured).expanduser()
    legacy = os.getenv("USER_STORE_PATH")
    if legacy:
        path = Path(legacy).expanduser()
        return path.with_suffix(path.suffix + ".sqlite3")
    return Path(__file__).resolve().parents[1] / "data" / "users.sqlite3"

_LEGACY_PATH = _resolve_legacy_path()
_DATABASE_PATH = _resolve_database_path()
_SESSION_HOURS = int(os.getenv("SESSION_HOURS", "168"))
_LOCK = threading.RLock()

def _empty() -> dict[str, Any]:
    return {"next_user_id": 1, "users": [], "sessions": [], "learning_evidence": [], "diagnostic_results": [], "vocabulary_lookups": [], "user_preferences": []}

def _connect() -> sqlite3.Connection:
    _DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    try:
        _DATABASE_PATH.parent.chmod(0o700)
    except OSError:
        pass
    connection = sqlite3.connect(str(_DATABASE_PATH), timeout=30, isolation_level=None)
    connection.row_factory = sqlite3.Row
    try:
        os.chmod(_DATABASE_PATH, 0o600)
    except OSError:
        connection.close()
        raise
    connection.execute("PRAGMA foreign_keys = ON")
    connection.execute("PRAGMA busy_timeout = 30000")
    connection.execute("PRAGMA journal_mode = WAL")
    return connection

def _payload(row: sqlite3.Row) -> dict[str, Any]:
    return json.loads(row["payload"])

def _initialize() -> None:
    with _LOCK:
        with closing(_connect()) as db:
            db.executescript("""
                CREATE TABLE IF NOT EXISTS store_meta (key TEXT PRIMARY KEY, value TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY, username_key TEXT NOT NULL UNIQUE,
                    payload TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS sessions (
                    token_hash TEXT PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                    expires_at TEXT NOT NULL, payload TEXT NOT NULL
                );
                CREATE INDEX IF NOT EXISTS idx_sessions_user ON sessions(user_id);
                CREATE TABLE IF NOT EXISTS learning_evidence (
                    id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                    payload TEXT NOT NULL
                );
                CREATE INDEX IF NOT EXISTS idx_evidence_user ON learning_evidence(user_id);
                CREATE TABLE IF NOT EXISTS diagnostic_results (
                    id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                    payload TEXT NOT NULL
                );
                CREATE INDEX IF NOT EXISTS idx_diagnostic_user ON diagnostic_results(user_id, id);
                CREATE TABLE IF NOT EXISTS vocabulary_lookups (
                    id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                    word_key TEXT NOT NULL, payload TEXT NOT NULL
                );
                CREATE INDEX IF NOT EXISTS idx_vocab_user_word ON vocabulary_lookups(user_id, word_key);
                CREATE TABLE IF NOT EXISTS user_preferences (
                    user_id INTEGER PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
                    payload TEXT NOT NULL
                );
            """)
            migrated = db.execute("SELECT value FROM store_meta WHERE key='json_import_complete'").fetchone()
            if migrated is None:
                legacy_data = _empty()
                if _LEGACY_PATH.exists():
                    try:
                        parsed = json.loads(_LEGACY_PATH.read_text(encoding="utf-8"))
                    except (OSError, json.JSONDecodeError) as exc:
                        raise RuntimeError(f"旧用户数据无法读取，SQLite 未切换：{_LEGACY_PATH}") from exc
                    if not isinstance(parsed, dict) or not isinstance(parsed.get("users"), list) or not isinstance(parsed.get("sessions"), list):
                        raise RuntimeError("旧用户数据格式不正确，SQLite 未切换；原文件保持不变。")
                    legacy_data.update(parsed)
                _write_to_connection(db, legacy_data)
                db.execute("INSERT INTO store_meta(key,value) VALUES('json_import_complete','1')")
                db.execute("INSERT OR REPLACE INTO store_meta(key,value) VALUES('schema_version','1')")

def _write_to_connection(db: sqlite3.Connection, data: dict[str, Any]) -> None:
    db.execute("BEGIN IMMEDIATE")
    try:
        for table in ("sessions", "learning_evidence", "diagnostic_results", "vocabulary_lookups", "user_preferences", "users"):
            db.execute(f"DELETE FROM {table}")
        for user in data.get("users", []):
            db.execute("INSERT INTO users(id,username_key,payload) VALUES(?,?,?)",
                       (user["id"], user["username"].strip().casefold(), json.dumps(user, ensure_ascii=False)))
        for session in data.get("sessions", []):
            db.execute("INSERT INTO sessions(token_hash,user_id,expires_at,payload) VALUES(?,?,?,?)",
                       (session["token_hash"], session["user_id"], session["expires_at"], json.dumps(session, ensure_ascii=False)))
        for item in data.get("learning_evidence", []):
            db.execute("INSERT INTO learning_evidence(id,user_id,payload) VALUES(?,?,?)",
                       (item["id"], item["user_id"], json.dumps(item, ensure_ascii=False)))
        for item in data.get("diagnostic_results", []):
            db.execute("INSERT INTO diagnostic_results(user_id,payload) VALUES(?,?)",
                       (item["user_id"], json.dumps(item, ensure_ascii=False)))
        for item in data.get("vocabulary_lookups", []):
            db.execute("INSERT INTO vocabulary_lookups(id,user_id,word_key,payload) VALUES(?,?,?,?)",
                       (item["id"], item["user_id"], item["word"], json.dumps(item, ensure_ascii=False)))
        for item in data.get("user_preferences", []):
            db.execute("INSERT INTO user_preferences(user_id,payload) VALUES(?,?)",
                       (item["user_id"], json.dumps(item, ensure_ascii=False)))
        db.execute("INSERT OR REPLACE INTO store_meta(key,value) VALUES('next_user_id',?)", (str(data.get("next_user_id", 1)),))
        db.commit()
    except Exception:
        db.rollback()
        raise

def _read() -> dict[str, Any]:
    _initialize()
    with _LOCK, closing(_connect()) as db:
        data = _empty()
        meta = db.execute("SELECT value FROM store_meta WHERE key='next_user_id'").fetchone()
        data["next_user_id"] = int(meta["value"]) if meta else 1
        data["users"] = [_payload(row) for row in db.execute("SELECT payload FROM users ORDER BY id")]
        data["sessions"] = [_payload(row) for row in db.execute("SELECT payload FROM sessions ORDER BY rowid")]
        data["learning_evidence"] = [_payload(row) for row in db.execute("SELECT payload FROM learning_evidence ORDER BY id")]
        data["diagnostic_results"] = [_payload(row) for row in db.execute("SELECT payload FROM diagnostic_results ORDER BY id")]
        data["vocabulary_lookups"] = [_payload(row) for row in db.execute("SELECT payload FROM vocabulary_lookups ORDER BY id")]
        data["user_preferences"] = [_payload(row) for row in db.execute("SELECT payload FROM user_preferences ORDER BY user_id")]
        return data

def _write(data: dict[str, Any]) -> None:
    _initialize()
    with _LOCK, _connect() as db:
        _write_to_connection(db, data)

def _public(user: dict[str, Any]) -> dict[str, Any]:
    return {key: user[key] for key in ("id", "username", "role", "is_active")}

def health_owner_initialized() -> bool:
    with _LOCK:
        data = _read()
        return any(isinstance(user, dict) and isinstance(user.get("username"), str) and user["username"].strip().casefold() == "leon" for user in data["users"])

def list_users() -> list[dict[str, Any]]:
    with _LOCK:
        return [_public(user) for user in sorted(_read()["users"], key=lambda item: item["id"])]

def find_user(username: str) -> dict[str, Any] | None:
    normalized = username.strip().casefold()
    with _LOCK:
        user = next((item for item in _read()["users"] if item["username"].strip().casefold() == normalized), None)
        return dict(user) if user else None

def get_user(user_id: int) -> dict[str, Any] | None:
    with _LOCK:
        user = next((item for item in _read()["users"] if item["id"] == user_id), None)
        return dict(user) if user else None

def save_user(user: dict[str, Any]) -> dict[str, Any]:
    with _LOCK:
        data = _read()
        existing = next((item for item in data["users"] if item["id"] == user.get("id")), None)
        if existing is None:
            user = dict(user); user["id"] = data["next_user_id"]; data["next_user_id"] += 1
            user.setdefault("created_at", datetime.now(timezone.utc).isoformat())
            user.setdefault("is_active", True); user.setdefault("role", "learner")
            data["users"].append(user)
        else:
            existing.update(user); user = existing
        _write(data)
        return _public(user)

def register_learner(username: str, password_hash: str) -> dict[str, Any]:
    normalized = username.strip()
    if normalized.casefold() == "leon": raise ValueError("Leon 是系统最高管理员保留账号，不能注册")
    with _LOCK:
        data = _read()
        if any(item["username"].casefold() == normalized.casefold() for item in data["users"]): raise ValueError("用户名已被使用，请换一个用户名")
        user = {"id": data["next_user_id"], "username": normalized, "password_hash": password_hash, "role": "learner", "is_active": True, "created_at": datetime.now(timezone.utc).isoformat()}
        data["next_user_id"] += 1; data["users"].append(user); _write(data)
        return _public(user)

def create_managed_user(username: str, password_hash: str, role: str) -> dict[str, Any]:
    normalized = username.strip()
    if normalized.casefold() == "leon": raise ValueError("Leon 是系统最高管理员保留账号")
    if role not in {"learner", "admin"}: raise ValueError("只能创建普通学习者或管理员账号")
    with _LOCK:
        data = _read()
        if any(item["username"].strip().casefold() == normalized.casefold() for item in data["users"]): raise ValueError("用户名已被使用，请换一个用户名")
        user = {"id": data["next_user_id"], "username": normalized, "password_hash": password_hash, "role": role, "is_active": True, "created_at": datetime.now(timezone.utc).isoformat()}
        data["next_user_id"] += 1; data["users"].append(user); _write(data)
        return _public(user)

def update_password_and_revoke_sessions(user_id: int, password_hash: str) -> bool:
    with _LOCK:
        data = _read(); user = next((item for item in data["users"] if item["id"] == user_id), None)
        if user is None: return False
        user["password_hash"] = password_hash
        data["sessions"] = [item for item in data["sessions"] if item["user_id"] != user_id]
        _write(data); return True

def update_user_status(user_id: int, active: bool) -> dict[str, Any] | None:
    with _LOCK:
        data = _read(); user = next((item for item in data["users"] if item["id"] == user_id), None)
        if user is None: return None
        user["is_active"] = active
        if not active: data["sessions"] = [item for item in data["sessions"] if item["user_id"] != user_id]
        _write(data); return _public(user)

def update_user(user_id: int, **changes: Any) -> dict[str, Any] | None:
    with _LOCK:
        data = _read(); user = next((item for item in data["users"] if item["id"] == user_id), None)
        if user is None: return None
        user.update(changes); _write(data); return _public(user)

def create_session(user_id: int) -> str:
    token = secrets.token_urlsafe(48)
    with _LOCK:
        data = _read(); account = next((item for item in data["users"] if item["id"] == user_id), None)
        if account is None or not account.get("is_active", False): raise ValueError("不能为不存在或已停用的账号创建会话")
        now = datetime.now(timezone.utc)
        data["sessions"] = [item for item in data["sessions"] if item["expires_at"] > now.isoformat()]
        data["sessions"].append({"user_id": user_id, "token_hash": hashlib.sha256(token.encode()).hexdigest(), "expires_at": (now + timedelta(hours=_SESSION_HOURS)).isoformat()})
        _write(data)
    return token

def resolve_session(token: str) -> dict[str, Any] | None:
    digest = hashlib.sha256(token.encode()).hexdigest()
    with _LOCK:
        data = _read(); session = next((item for item in data["sessions"] if item["token_hash"] == digest), None)
        if session is None: return None
        if session["expires_at"] <= datetime.now(timezone.utc).isoformat():
            data["sessions"].remove(session); _write(data); return None
        user = next((item for item in data["users"] if item["id"] == session["user_id"]), None)
        return dict(user) if user and user["is_active"] else None

def revoke_token(token: str) -> None:
    digest = hashlib.sha256(token.encode()).hexdigest()
    with _LOCK:
        data = _read(); data["sessions"] = [item for item in data["sessions"] if item["token_hash"] != digest]; _write(data)

def revoke_user_sessions(user_id: int) -> None:
    with _LOCK:
        data = _read(); data["sessions"] = [item for item in data["sessions"] if item["user_id"] != user_id]; _write(data)

def provision_owner(password_hash: str) -> dict[str, Any]:
    with _LOCK:
        data = _read(); owner = next((item for item in data["users"] if item["username"].casefold() == "leon"), None)
        if owner is not None: return _public(owner)
        return save_user({"username": "Leon", "password_hash": password_hash, "role": "super_admin", "is_active": True})

def store_path() -> str:
    return str(_DATABASE_PATH.expanduser().resolve())

def legacy_store_path() -> str:
    return str(_LEGACY_PATH.expanduser().resolve())

def store_path_fingerprint() -> str:
    return hashlib.sha256(store_path().encode()).hexdigest()

def append_learning_evidence(record: dict[str, Any]) -> dict[str, Any]:
    with _LOCK:
        data = _read(); entry = dict(record); entry["id"] = max((item["id"] for item in data["learning_evidence"]), default=0) + 1
        data["learning_evidence"].append(entry); _write(data); return dict(entry)

def list_learning_evidence(user_id: int) -> list[dict[str, Any]]:
    with _LOCK:
        return [dict(item) for item in _read()["learning_evidence"] if item["user_id"] == user_id]

def save_diagnostic_result(user_id: int, result: dict[str, Any]) -> dict[str, Any]:
    with _LOCK:
        data = _read(); entry = {"user_id": user_id, **dict(result), "created_at": datetime.now(timezone.utc).isoformat()}
        data["diagnostic_results"].append(entry); _write(data); return dict(entry)

def latest_diagnostic_result(user_id: int) -> dict[str, Any] | None:
    with _LOCK:
        matches = [item for item in _read()["diagnostic_results"] if item["user_id"] == user_id]
        return dict(matches[-1]) if matches else None

def append_vocabulary_lookup(user_id: int, word: str, context: str) -> dict[str, Any]:
    normalized = word.strip().casefold()
    with _LOCK:
        data = _read(); matches = [item for item in data["vocabulary_lookups"] if item["user_id"] == user_id and item["word"] == normalized]
        entry = {"id": max((item["id"] for item in data["vocabulary_lookups"]), default=0) + 1, "user_id": user_id, "word": normalized, "context": context[:500], "lookup_count": len(matches) + 1, "created_at": datetime.now(timezone.utc).isoformat()}
        data["vocabulary_lookups"].append(entry); _write(data); return dict(entry)

def list_vocabulary_lookups(user_id: int) -> list[dict[str, Any]]:
    with _LOCK:
        return [dict(item) for item in _read()["vocabulary_lookups"] if item["user_id"] == user_id]

def get_user_identity(user_id: int) -> dict[str, Any] | None:
    with _LOCK:
        user = next((entry for entry in _read()["users"] if entry["id"] == user_id), None)
        identity = user.get("story_identity") if user else None
        return dict(identity) if identity else None

def set_user_identity_once(user_id: int, identity: dict[str, Any]) -> dict[str, Any]:
    with _LOCK:
        data = _read(); user = next((entry for entry in data["users"] if entry["id"] == user_id), None)
        if user is None: raise KeyError("账号不存在")
        if user.get("story_identity"): raise ValueError("故事主角身份已经确认，不能修改")
        user["story_identity"] = dict(identity); _write(data); return dict(user["story_identity"])

def get_user_preferences(user_id: int) -> dict[str, Any]:
    with _LOCK:
        item = next((entry for entry in _read()["user_preferences"] if entry["user_id"] == user_id), None)
        return dict(item) if item else {"user_id": user_id, "daily_goal_minutes": 60, "story_protagonist": None}

def update_user_preferences(user_id: int, **changes: Any) -> dict[str, Any]:
    with _LOCK:
        data = _read(); item = next((entry for entry in data["user_preferences"] if entry["user_id"] == user_id), None)
        if item is None: item = {"user_id": user_id, "daily_goal_minutes": 60}; data["user_preferences"].append(item)
        item.update(changes); _write(data); return dict(item)

def create_owner_once(password_hash: str) -> dict[str, Any]:
    with _LOCK:
        data = _read()
        if any(item["username"].casefold() == "leon" for item in data["users"]): raise ValueError("最高管理员账号已经初始化")
        return save_user({"username": "Leon", "password_hash": password_hash, "role": "super_admin", "is_active": True})
