"""Small JSON-file store used during development before the final database is introduced.

The store is intentionally isolated behind functions so it can later be replaced by a
SQLite repository without changing API routes or domain rules.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
import hashlib
import json
import os
from pathlib import Path
import secrets
import threading
from typing import Any

def _resolve_store_path() -> Path:
    configured = os.getenv("USER_STORE_PATH")
    return Path(configured).expanduser() if configured else Path(__file__).resolve().parents[1] / "data" / "users.json"


_STORE_PATH = _resolve_store_path()
_SESSION_HOURS = int(os.getenv("SESSION_HOURS", "168"))
_LOCK = threading.RLock()


def _empty() -> dict[str, Any]:
    return {"next_user_id": 1, "users": [], "sessions": [], "learning_evidence": [], "speech_evidence_tokens": [], "diagnostic_results": [], "vocabulary_lookups": [], "user_preferences": [], "vocabulary_review_states": [], "study_sessions": []}


def _read() -> dict[str, Any]:
    if not _STORE_PATH.exists():
        return _empty()
    try:
        data = json.loads(_STORE_PATH.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise RuntimeError(f"用户数据文件无法读取：{_STORE_PATH}") from exc
    if not isinstance(data, dict) or not isinstance(data.get("users"), list) or not isinstance(data.get("sessions"), list):
        raise RuntimeError("用户数据文件格式不正确，已停止写入以避免覆盖数据。")
    data.setdefault("next_user_id", 1)
    data.setdefault("learning_evidence", [])
    data.setdefault("speech_evidence_tokens", [])
    data.setdefault("diagnostic_results", [])
    data.setdefault("vocabulary_lookups", [])
    data.setdefault("user_preferences", [])
    data.setdefault("vocabulary_review_states", [])
    data.setdefault("study_sessions", [])
    # Remove plaintext proof tokens left by earlier development builds while
    # preserving replay protection for already-recorded submissions.
    migrated_tokens = False
    for item in data.get("speech_evidence_tokens", []):
        legacy_token = item.pop("token", None)
        if legacy_token and not item.get("token_hash"):
            item["token_hash"] = hashlib.sha256(legacy_token.encode("utf-8")).hexdigest()
            migrated_tokens = True
        elif legacy_token:
            migrated_tokens = True
    for item in data.get("learning_evidence", []):
        legacy_token = item.pop("speech_evidence_token", None)
        if legacy_token and not item.get("speech_evidence_token_hash"):
            item["speech_evidence_token_hash"] = hashlib.sha256(legacy_token.encode("utf-8")).hexdigest()
            migrated_tokens = True
        elif legacy_token:
            migrated_tokens = True
    if migrated_tokens:
        _write(data)
    return data


def _write(data: dict[str, Any]) -> None:
    _STORE_PATH.parent.mkdir(parents=True, exist_ok=True)
    temporary = _STORE_PATH.with_suffix(_STORE_PATH.suffix + ".tmp")
    temporary.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    os.replace(temporary, _STORE_PATH)


def _public(user: dict[str, Any]) -> dict[str, Any]:
    return {**{key: user[key] for key in ("id", "username", "role", "is_active")}, "profile_gender": user.get("profile_gender") or (user.get("story_identity") or {}).get("gender"), "story_identity_confirmed": bool(user.get("story_identity"))}


def health_owner_initialized() -> bool:
    """Check store readability without requiring every legacy user row to be listable.

    Old development stores may contain unrelated incomplete test rows. Those rows
    must not make the health endpoint reject a valid existing Leon session.
    """
    with _LOCK:
        data = _read()
        return any(
            isinstance(user, dict)
            and isinstance(user.get("username"), str)
            and user["username"].strip().casefold() == "leon"
            for user in data["users"]
        )


def list_users() -> list[dict[str, Any]]:
    with _LOCK:
        data = _read()
        return [_public(user) for user in sorted(data["users"], key=lambda item: item["id"])]


def find_user(username: str) -> dict[str, Any] | None:
    with _LOCK:
        data = _read()
        normalized = username.strip().casefold()
        user = next((item for item in data["users"] if item["username"].strip().casefold() == normalized), None)
        return dict(user) if user else None


def get_user(user_id: int) -> dict[str, Any] | None:
    with _LOCK:
        data = _read()
        user = next((item for item in data["users"] if item["id"] == user_id), None)
        return dict(user) if user else None


def save_user(user: dict[str, Any]) -> dict[str, Any]:
    with _LOCK:
        data = _read()
        existing = next((item for item in data["users"] if item["id"] == user.get("id")), None)
        if existing is None:
            user = dict(user)
            user["id"] = data["next_user_id"]
            data["next_user_id"] += 1
            user.setdefault("created_at", datetime.now(timezone.utc).isoformat())
            user.setdefault("is_active", True)
            user.setdefault("role", "learner")
            data["users"].append(user)
        else:
            existing.update(user)
            user = existing
        _write(data)
        return _public(user)


def register_learner(username: str, password_hash: str) -> dict[str, Any]:
    """Atomically create a public self-service account with learner-only privileges."""
    normalized = username.strip()
    if normalized.casefold() == "leon":
        raise ValueError("Leon 是系统最高管理员保留账号，不能注册")
    with _LOCK:
        data = _read()
        if any(item["username"].casefold() == normalized.casefold() for item in data["users"]):
            raise ValueError("用户名已被使用，请换一个用户名")
        user = {
            "id": data["next_user_id"],
            "username": normalized,
            "password_hash": password_hash,
            "role": "learner",
            "is_active": True,
            "created_at": datetime.now(timezone.utc).isoformat(),
        }
        data["next_user_id"] += 1
        data["users"].append(user)
        _write(data)
        return _public(user)



def create_managed_user(username: str, password_hash: str, role: str) -> dict[str, Any]:
    """Create an administrator-managed account with uniqueness enforced atomically."""
    normalized = username.strip()
    if normalized.casefold() == "leon":
        raise ValueError("Leon 是系统最高管理员保留账号")
    if role not in {"learner", "admin"}:
        raise ValueError("只能创建普通学习者或管理员账号")
    with _LOCK:
        data = _read()
        if any(item["username"].strip().casefold() == normalized.casefold() for item in data["users"]):
            raise ValueError("用户名已被使用，请换一个用户名")
        user = {
            "id": data["next_user_id"],
            "username": normalized,
            "password_hash": password_hash,
            "role": role,
            "is_active": True,
            "created_at": datetime.now(timezone.utc).isoformat(),
        }
        data["next_user_id"] += 1
        data["users"].append(user)
        _write(data)
        return _public(user)


def update_password_and_revoke_sessions(user_id: int, password_hash: str) -> bool:
    """Atomically replace a password hash and revoke every session for that account."""
    with _LOCK:
        data = _read()
        user = next((item for item in data["users"] if item["id"] == user_id), None)
        if user is None:
            return False
        user["password_hash"] = password_hash
        data["sessions"] = [item for item in data["sessions"] if item["user_id"] != user_id]
        _write(data)
        return True


def update_user_status(user_id: int, active: bool) -> dict[str, Any] | None:
    """Update account activation and revoke sessions in the same store transaction."""
    with _LOCK:
        data = _read()
        user = next((item for item in data["users"] if item["id"] == user_id), None)
        if user is None:
            return None
        user["is_active"] = active
        if not active:
            data["sessions"] = [item for item in data["sessions"] if item["user_id"] != user_id]
        _write(data)
        return _public(user)

def update_user(user_id: int, **changes: Any) -> dict[str, Any] | None:
    with _LOCK:
        data = _read()
        user = next((item for item in data["users"] if item["id"] == user_id), None)
        if user is None:
            return None
        user.update(changes)
        _write(data)
        return _public(user)


def create_session(user_id: int) -> str:
    token = secrets.token_urlsafe(48)
    with _LOCK:
        data = _read()
        account = next((item for item in data["users"] if item["id"] == user_id), None)
        if account is None or not account.get("is_active", False):
            raise ValueError("不能为不存在或已停用的账号创建会话")
        # Enforce one active device session per account. This replacement happens
        # under the same store lock as token creation, so concurrent logins cannot
        # leave multiple valid sessions for this user.
        now_iso = datetime.now(timezone.utc).isoformat()
        data["sessions"] = [
            item for item in data["sessions"]
            if item["expires_at"] > now_iso and item["user_id"] != user_id
        ]
        data["sessions"].append({
            "user_id": user_id,
            "token_hash": hashlib.sha256(token.encode("utf-8")).hexdigest(),
            "expires_at": (datetime.now(timezone.utc) + timedelta(hours=_SESSION_HOURS)).isoformat(),
        })
        _write(data)
    return token


def resolve_session(token: str) -> dict[str, Any] | None:
    digest = hashlib.sha256(token.encode("utf-8")).hexdigest()
    with _LOCK:
        data = _read()
        session = next((item for item in data["sessions"] if item["token_hash"] == digest), None)
        if session is None:
            return None
        if session["expires_at"] <= datetime.now(timezone.utc).isoformat():
            data["sessions"].remove(session)
            _write(data)
            return None
        # Also normalize legacy stores that may already contain multiple sessions
        # for one account: list order is creation order, so retain only the newest.
        account_sessions = [
            item for item in data["sessions"]
            if item["user_id"] == session["user_id"]
            and item["expires_at"] > datetime.now(timezone.utc).isoformat()
        ]
        newest = account_sessions[-1] if account_sessions else None
        if newest is not None and newest["token_hash"] != digest:
            data["sessions"] = [
                item for item in data["sessions"]
                if item["user_id"] != session["user_id"] or item["token_hash"] == newest["token_hash"]
            ]
            _write(data)
            return None
        if len(account_sessions) > 1:
            newest_hash = newest["token_hash"]
            data["sessions"] = [
                item for item in data["sessions"]
                if item["user_id"] != session["user_id"] or item["token_hash"] == newest_hash
            ]
            _write(data)
        user = next((item for item in data["users"] if item["id"] == session["user_id"]), None)
        return dict(user) if user and user["is_active"] else None


def revoke_token(token: str) -> None:
    digest = hashlib.sha256(token.encode("utf-8")).hexdigest()
    with _LOCK:
        data = _read()
        data["sessions"] = [item for item in data["sessions"] if item["token_hash"] != digest]
        _write(data)


def revoke_user_sessions(user_id: int) -> None:
    with _LOCK:
        data = _read()
        data["sessions"] = [item for item in data["sessions"] if item["user_id"] != user_id]
        _write(data)


def provision_owner(password_hash: str) -> dict[str, Any]:
    """Backward-compatible first-run helper that never resets an existing owner.

    Older setup code called this function on every start. Reusing that behavior could
    silently replace Leon's password and revoke sessions. Existing accounts are now
    returned unchanged; only a genuinely missing owner can be created.
    """
    with _LOCK:
        data = _read()
        owner = next(
            (item for item in data["users"] if item["username"].casefold() == "leon"),
            None,
        )
        if owner is not None:
            return _public(owner)
        return save_user({
            "username": "Leon",
            "password_hash": password_hash,
            "role": "super_admin",
            "is_active": True,
        })


def store_path() -> str:
    return str(_STORE_PATH.expanduser().resolve())


def store_path_fingerprint() -> str:
    """Opaque identifier for comparing the active account-store path safely."""
    resolved = str(_STORE_PATH.expanduser().resolve())
    return hashlib.sha256(resolved.encode("utf-8")).hexdigest()


def issue_speech_evidence_token(user_id: int, transcript: str, scenario_id: str, task_id: str) -> str:
    normalized = " ".join(transcript.casefold().strip().split())
    if not normalized:
        raise ValueError("录音转写为空，不能签发口语证据")
    token = secrets.token_urlsafe(32)
    with _LOCK:
        data = _read()
        now = datetime.now(timezone.utc)
        data["speech_evidence_tokens"] = [
            item for item in data.get("speech_evidence_tokens", [])
            if item.get("expires_at", "") > now.isoformat()
        ]
        data["speech_evidence_tokens"].append({
            "token_hash": hashlib.sha256(token.encode("utf-8")).hexdigest(),
            "user_id": user_id, "transcript": normalized,
            "scenario_id": scenario_id, "task_id": task_id,
            "expires_at": (now + timedelta(minutes=10)).isoformat(),
        })
        _write(data)
    return token


def validate_speech_evidence_token(
    user_id: int, token: str, transcript: str, scenario_id: str, task_id: str,
) -> bool:
    normalized = " ".join(transcript.casefold().strip().split())
    token_hash = hashlib.sha256(token.encode("utf-8")).hexdigest()
    with _LOCK:
        data = _read()
        existing = next((item for item in data["learning_evidence"] if item.get("speech_evidence_token_hash") == token_hash), None)
        if existing is not None:
            if all(existing.get(key) == value for key, value in {
                "user_id": user_id, "answer": transcript,
                "scenario_id": scenario_id, "task_id": task_id,
            }.items()):
                return True
            raise ValueError("这段录音已经用于另一条提交，不能重复计入学习证据")
        token_record = next((item for item in data.get("speech_evidence_tokens", []) if item.get("token_hash") == token_hash), None)
        if token_record is None:
            raise ValueError("录音凭证无效或已过期，请重新录音")
        if token_record.get("user_id") != user_id:
            raise ValueError("录音凭证与当前账号不匹配")
        if token_record.get("scenario_id") != scenario_id or token_record.get("task_id") != task_id:
            raise ValueError("录音凭证与当前情境任务不匹配")
        if token_record.get("expires_at", "") <= datetime.now(timezone.utc).isoformat():
            raise ValueError("录音凭证已过期，请重新录音")
        if token_record.get("transcript") != normalized:
            raise ValueError("提交文本与录音识别结果不一致，请重新录音")
    return True


def append_learning_evidence(record: dict[str, Any]) -> dict[str, Any]:
    with _LOCK:
        data = _read()
        entry = dict(record)
        speech_token = entry.pop("speech_evidence_token", None)
        if speech_token:
            entry["speech_evidence_token_hash"] = hashlib.sha256(speech_token.encode("utf-8")).hexdigest()
        submission_id = entry.get("submission_id")
        if submission_id:
            existing = next((
                item for item in data["learning_evidence"]
                if item.get("user_id") == entry.get("user_id")
                and item.get("submission_id") == submission_id
            ), None)
            if existing is not None:
                same_request = all(existing.get(key) == entry.get(key) for key in (
                    "user_id", "scenario_id", "task_id", "answer", "skill", "modality", "speech_evidence_token_hash", "source", "pronunciation",
                ))
                if not same_request:
                    raise ValueError("提交编号已用于其他答案，请重新开始本题")
                return {**dict(existing), "_duplicate_submission": True}
        if speech_token:
            token_hash = entry["speech_evidence_token_hash"]
            normalized = " ".join(str(entry.get("answer", "")).casefold().strip().split())
            existing = next((item for item in data["learning_evidence"] if item.get("speech_evidence_token_hash") == token_hash), None)
            if existing is not None:
                same_request = all(existing.get(key) == entry.get(key) for key in ("user_id", "scenario_id", "task_id", "answer", "skill", "modality"))
                if not same_request:
                    raise ValueError("这段录音已经用于另一条提交，不能重复计入学习证据")
                return {**dict(existing), "_duplicate_submission": True}
            token_record = next((item for item in data.get("speech_evidence_tokens", []) if item.get("token_hash") == token_hash), None)
            if token_record is None:
                raise ValueError("录音凭证无效或已过期，请重新录音")
            if token_record.get("user_id") != entry.get("user_id"):
                raise ValueError("录音凭证与当前账号不匹配")
            if token_record.get("scenario_id") != entry.get("scenario_id") or token_record.get("task_id") != entry.get("task_id"):
                raise ValueError("录音凭证与当前情境任务不匹配")
            if token_record.get("expires_at", "") <= datetime.now(timezone.utc).isoformat():
                data["speech_evidence_tokens"].remove(token_record)
                _write(data)
                raise ValueError("录音凭证已过期，请重新录音")
            if token_record.get("transcript") != normalized:
                raise ValueError("提交文本与录音识别结果不一致，请重新录音")
            data["speech_evidence_tokens"].remove(token_record)
        entry["id"] = len(data["learning_evidence"]) + 1
        data["learning_evidence"].append(entry)
        _write(data)
        return dict(entry)


def list_learning_evidence(user_id: int) -> list[dict[str, Any]]:
    with _LOCK:
        data = _read()
        return [dict(item) for item in data["learning_evidence"] if item["user_id"] == user_id]



def save_diagnostic_result(user_id: int, result: dict[str, Any]) -> dict[str, Any]:
    with _LOCK:
        data = _read()
        entry = {"user_id": user_id, **dict(result), "created_at": datetime.now(timezone.utc).isoformat()}
        data["diagnostic_results"].append(entry)
        _write(data)
        return dict(entry)


def latest_diagnostic_result(user_id: int) -> dict[str, Any] | None:
    with _LOCK:
        data = _read()
        matches = [item for item in data["diagnostic_results"] if item["user_id"] == user_id]
        return dict(matches[-1]) if matches else None



def append_vocabulary_lookup(user_id: int, word: str, context: str) -> dict[str, Any]:
    normalized = word.strip().casefold()
    with _LOCK:
        data = _read()
        matches = [item for item in data["vocabulary_lookups"]
                   if item["user_id"] == user_id and item["word"] == normalized]
        now = datetime.now(timezone.utc)
        states = data.setdefault("vocabulary_review_states", [])
        state = next((item for item in states if item["user_id"] == user_id and item["word"] == normalized), None)
        if state is None:
            state = {
                "user_id": user_id, "word": normalized, "repetitions": 0,
                "interval_days": 0, "due_at": now.isoformat(),
                "last_reviewed_at": None, "status": "new",
            }
            states.append(state)
        else:
            # Voluntary lookup is evidence that recall was not immediate; put it back in the due queue.
            state["repetitions"] = 0
            state["interval_days"] = 0
            state["due_at"] = now.isoformat()
            state["status"] = "learning"
        entry = {
            "id": len(data["vocabulary_lookups"]) + 1,
            "user_id": user_id,
            "word": normalized,
            "context": context[:500],
            "lookup_count": len(matches) + 1,
            "created_at": now.isoformat(),
        }
        data["vocabulary_lookups"].append(entry)
        _write(data)
        return dict(entry)


def list_vocabulary_lookups(user_id: int) -> list[dict[str, Any]]:
    with _LOCK:
        data = _read()
        return [dict(item) for item in data["vocabulary_lookups"] if item["user_id"] == user_id]



def get_user_identity(user_id: int) -> dict[str, Any] | None:
    with _LOCK:
        data = _read()
        user = next((entry for entry in data["users"] if entry["id"] == user_id), None)
        if user is None:
            return None
        identity = user.get("story_identity")
        if identity:
            return dict(identity)
        gender = user.get("profile_gender")
        return {"gender": gender} if gender in {"male", "female"} else None


def set_user_identity_once(user_id: int, identity: dict[str, Any]) -> dict[str, Any]:
    with _LOCK:
        data = _read()
        user = next((entry for entry in data["users"] if entry["id"] == user_id), None)
        if user is None:
            raise KeyError("账号不存在")
        if user.get("story_identity"):
            raise ValueError("故事主角身份已经确认，不能修改")
        user["story_identity"] = dict(identity)
        _write(data)
        return dict(user["story_identity"])


def get_user_preferences(user_id: int) -> dict[str, Any]:
    with _LOCK:
        data = _read()
        item = next((entry for entry in data["user_preferences"] if entry["user_id"] == user_id), None)
        return dict(item) if item else {"user_id": user_id, "daily_goal_minutes": 60, "story_protagonist": None}


def update_user_preferences(user_id: int, **changes: Any) -> dict[str, Any]:
    with _LOCK:
        data = _read()
        item = next((entry for entry in data["user_preferences"] if entry["user_id"] == user_id), None)
        if item is None:
            item = {"user_id": user_id, "daily_goal_minutes": 60}
            data["user_preferences"].append(item)
        item.update(changes)
        _write(data)
        return dict(item)



def create_owner_once(password_hash: str) -> dict[str, Any]:
    """Create Leon only when no owner account exists; never overwrite an existing owner."""
    with _LOCK:
        data = _read()
        if any(item["username"].casefold() == "leon" for item in data["users"]):
            raise ValueError("最高管理员账号已经初始化")
        return save_user({
            "username": "Leon",
            "password_hash": password_hash,
            "role": "super_admin",
            "is_active": True,
        })


def admin_set_user_gender(user_id: int, gender: str) -> dict[str, Any] | None:
    """Set gender only before the account's permanent story identity is confirmed."""
    if gender not in {"male", "female"}:
        raise ValueError("性别只能设置为男或女")
    with _LOCK:
        data = _read()
        user = next((item for item in data["users"] if item["id"] == user_id), None)
        if user is None:
            return None
        if user.get("story_identity"):
            raise ValueError("该账号已确认永久故事身份，不能再修改性别")
        user["profile_gender"] = gender
        _write(data)
        return _public(user)


def delete_user_and_learning_data(user_id: int) -> bool:
    """Delete one learner and all user-owned records in one storage write."""
    with _LOCK:
        data = _read()
        if not any(item["id"] == user_id for item in data["users"]):
            return False
        data["users"] = [item for item in data["users"] if item["id"] != user_id]
        for key in ("sessions", "learning_evidence", "diagnostic_results", "vocabulary_lookups", "user_preferences", "vocabulary_review_states", "study_sessions"):
            data[key] = [item for item in data.get(key, []) if item.get("user_id") != user_id]
        _write(data)
        return True


def list_vocabulary_review_states(user_id: int) -> list[dict[str, Any]]:
    """Return persisted review state and safely initialize legacy lookup-only records."""
    with _LOCK:
        data = _read()
        states = data.setdefault("vocabulary_review_states", [])
        known = {item.get("word") for item in states if item.get("user_id") == user_id}
        now = datetime.now(timezone.utc).isoformat()
        changed = False
        for lookup in data.get("vocabulary_lookups", []):
            word = lookup.get("word")
            if lookup.get("user_id") == user_id and word and word not in known:
                states.append({
                    "user_id": user_id, "word": word, "repetitions": 0,
                    "interval_days": 0, "due_at": now,
                    "last_reviewed_at": None, "status": "new",
                })
                known.add(word)
                changed = True
        if changed:
            _write(data)
        return [dict(item) for item in states if item.get("user_id") == user_id]


def grade_vocabulary_review(user_id: int, word: str, rating: str) -> dict[str, Any] | None:
    """Schedule the next retrieval attempt using a conservative, explainable interval ladder."""
    if rating not in {"again", "remember"}:
        raise ValueError("复习结果无效")
    normalized = word.strip().casefold()
    if not normalized:
        raise ValueError("单词不能为空")
    # Migrate lookup-only records before attempting to grade a legacy review item.
    list_vocabulary_review_states(user_id)
    with _LOCK:
        data = _read()
        state = next(
            (item for item in data.setdefault("vocabulary_review_states", [])
             if item.get("user_id") == user_id and item.get("word") == normalized),
            None,
        )
        if state is None:
            return None
        now = datetime.now(timezone.utc)
        if rating == "again":
            state["repetitions"] = 0
            state["interval_days"] = 0
            state["due_at"] = (now + timedelta(minutes=10)).isoformat()
            state["status"] = "learning"
        else:
            repetitions = int(state.get("repetitions", 0)) + 1
            interval = {1: 1, 2: 3, 3: 7, 4: 14}.get(repetitions, min(60, max(14, int(state.get("interval_days", 14)) * 2)))
            state["repetitions"] = repetitions
            state["interval_days"] = interval
            state["due_at"] = (now + timedelta(days=interval)).isoformat()
            state["status"] = "reviewing" if repetitions < 3 else "stable"
        state["last_reviewed_at"] = now.isoformat()
        _write(data)
        return dict(state)


def start_study_session(user_id: int, activity: str) -> dict[str, Any]:
    """Start a foreground learning session; elapsed time is credited only by heartbeats."""
    import uuid
    if activity not in {"lesson", "practice", "diagnostic"}:
        raise ValueError("学习活动类型无效")
    now = datetime.now(timezone.utc)
    entry = {
        "id": uuid.uuid4().hex,
        "user_id": user_id,
        "activity": activity,
        "started_at": now.isoformat(),
        "last_heartbeat_at": now.isoformat(),
        "duration_seconds": 0,
        "is_active": True,
        "ended_at": None,
    }
    with _LOCK:
        data = _read()
        sessions = data.setdefault("study_sessions", [])
        # One active foreground session per learner prevents two open tabs from
        # double-counting the same wall-clock time.
        for previous_session in sessions:
            if previous_session.get("user_id") != user_id or not previous_session.get("is_active") or previous_session.get("ended_at"):
                continue
            try:
                previous_at = datetime.fromisoformat(previous_session["last_heartbeat_at"])
                elapsed = max(0.0, (now - previous_at).total_seconds())
                previous_session["duration_seconds"] = max(
                    0.0,
                    float(previous_session.get("duration_seconds", 0.0))
                    + (min(elapsed, 45.0) if previous_session.get("is_active") else 0.0),
                )
            except (KeyError, TypeError, ValueError):
                pass
            previous_session["last_heartbeat_at"] = now.isoformat()
            previous_session["is_active"] = False
            previous_session["ended_at"] = now.isoformat()
        sessions.append(entry)
        _write(data)
    return dict(entry)


def heartbeat_study_session(user_id: int, session_id: str, active: bool = True) -> dict[str, Any] | None:
    """Accumulate foreground time, capping missed heartbeats to avoid idle inflation."""
    with _LOCK:
        data = _read()
        entry = next((item for item in data.setdefault("study_sessions", [])
                      if item.get("id") == session_id and item.get("user_id") == user_id), None)
        if entry is None or entry.get("ended_at"):
            return None
        now = datetime.now(timezone.utc)
        previous = datetime.fromisoformat(entry["last_heartbeat_at"])
        if entry.get("is_active"):
            elapsed = max(0.0, (now - previous).total_seconds())
            entry["duration_seconds"] = max(
                0.0,
                float(entry.get("duration_seconds", 0.0)) + min(elapsed, 45.0),
            )
        entry["last_heartbeat_at"] = now.isoformat()
        entry["is_active"] = bool(active)
        _write(data)
        return dict(entry)


def finish_study_session(user_id: int, session_id: str) -> dict[str, Any] | None:
    result = heartbeat_study_session(user_id, session_id, active=False)
    if result is None:
        return None
    with _LOCK:
        data = _read()
        entry = next((item for item in data.get("study_sessions", [])
                      if item.get("id") == session_id and item.get("user_id") == user_id), None)
        if entry is None:
            return None
        entry["ended_at"] = datetime.now(timezone.utc).isoformat()
        entry["is_active"] = False
        _write(data)
        return dict(entry)


def list_study_sessions(user_id: int) -> list[dict[str, Any]]:
    with _LOCK:
        data = _read()
        return [dict(item) for item in data.get("study_sessions", []) if item.get("user_id") == user_id]
