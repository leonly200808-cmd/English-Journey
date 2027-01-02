"""Authentication use-cases, isolated from HTTP routes and the learning application."""
from __future__ import annotations

import logging
import threading
import time

from . import repository
from .passwords import PasswordHashError, hash_password, verify_password

logger = logging.getLogger("english_journey.auth")

_LOGIN_WINDOW_SECONDS = 15 * 60
_LOGIN_MAX_FAILURES = 8
_LOGIN_FAILURES: dict[str, list[float]] = {}
_LOGIN_FAILURES_LOCK = threading.Lock()


class InvalidCredentials(Exception):
    pass


class LoginRateLimited(Exception):
    pass


class AccountStoreUnavailable(Exception):
    pass


class AccountConflict(Exception):
    pass


class InvalidCurrentPassword(Exception):
    pass


def normalize_username(username: str) -> str:
    return username.strip()


def _login_client_key(client_host: str, username: str) -> str:
    return f"{client_host}:{normalize_username(username).casefold()}"


def _login_is_limited(client_key: str, now: float | None = None) -> bool:
    current = time.monotonic() if now is None else now
    with _LOGIN_FAILURES_LOCK:
        recent = [stamp for stamp in _LOGIN_FAILURES.get(client_key, []) if current - stamp < _LOGIN_WINDOW_SECONDS]
        if recent:
            _LOGIN_FAILURES[client_key] = recent
        else:
            _LOGIN_FAILURES.pop(client_key, None)
        return len(recent) >= _LOGIN_MAX_FAILURES


def _record_login_failure(client_key: str, now: float | None = None) -> None:
    current = time.monotonic() if now is None else now
    with _LOGIN_FAILURES_LOCK:
        if client_key not in _LOGIN_FAILURES and len(_LOGIN_FAILURES) >= 1024:
            oldest_key = min(_LOGIN_FAILURES, key=lambda key: max(_LOGIN_FAILURES[key], default=current))
            _LOGIN_FAILURES.pop(oldest_key, None)
        recent = [stamp for stamp in _LOGIN_FAILURES.get(client_key, []) if current - stamp < _LOGIN_WINDOW_SECONDS]
        recent.append(current)
        _LOGIN_FAILURES[client_key] = recent


def _clear_login_failures(client_key: str) -> None:
    with _LOGIN_FAILURES_LOCK:
        _LOGIN_FAILURES.pop(client_key, None)


def authenticate(username: str, password: str, client_host: str, request_id: str = "-") -> dict:
    normalized = normalize_username(username)
    client_key = _login_client_key(client_host, normalized)
    if _login_is_limited(client_key):
        raise LoginRateLimited()
    try:
        user = repository.find_user(normalized)
    except Exception as exc:
        logger.error("auth_store_unavailable request_id=%s operation=find_user error_type=%s", request_id, type(exc).__name__)
        raise AccountStoreUnavailable() from exc

    if user is None:
        _record_login_failure(client_key)
        logger.info("auth_login_rejected request_id=%s reason=account_not_found", request_id)
        raise InvalidCredentials()
    if not user.get("is_active", False):
        _record_login_failure(client_key)
        logger.info("auth_login_rejected request_id=%s reason=account_inactive", request_id)
        raise InvalidCredentials()

    try:
        password_matches = verify_password(password, user["password_hash"])
    except PasswordHashError as exc:
        _record_login_failure(client_key)
        logger.error("auth_login_rejected request_id=%s reason=password_hash_error error_type=%s", request_id, type(exc).__name__)
        raise InvalidCredentials() from exc
    except (KeyError, TypeError) as exc:
        _record_login_failure(client_key)
        logger.error("auth_login_rejected request_id=%s reason=password_hash_missing_or_invalid error_type=%s", request_id, type(exc).__name__)
        raise InvalidCredentials() from exc

    if not password_matches:
        _record_login_failure(client_key)
        logger.info("auth_login_rejected request_id=%s reason=password_mismatch", request_id)
        raise InvalidCredentials()

    try:
        token = repository.create_session(user["id"])
    except Exception as exc:
        logger.error("auth_store_unavailable request_id=%s operation=create_session error_type=%s", request_id, type(exc).__name__)
        raise AccountStoreUnavailable() from exc

    _clear_login_failures(client_key)
    logger.info("auth_login_succeeded request_id=%s user_id=%s", request_id, user["id"])
    return {"access_token": token, "token_type": "bearer", "user": {
        "id": user["id"], "username": user["username"], "role": user["role"], "is_active": user["is_active"]
    }}


def register_learner(username: str, password: str) -> dict:
    try:
        return repository.register_learner(normalize_username(username), hash_password(password))
    except ValueError as exc:
        raise AccountConflict(str(exc)) from exc
    except Exception as exc:
        logger.error("auth_store_unavailable operation=register error_type=%s", type(exc).__name__)
        raise AccountStoreUnavailable() from exc


def resolve_session(token: str):
    try:
        return repository.resolve_session(token)
    except Exception as exc:
        logger.error("auth_store_unavailable operation=resolve_session error_type=%s", type(exc).__name__)
        raise AccountStoreUnavailable() from exc


def logout(token: str) -> None:
    try:
        repository.revoke_session(token)
    except Exception as exc:
        logger.error("auth_store_unavailable operation=revoke_session error_type=%s", type(exc).__name__)
        raise AccountStoreUnavailable() from exc


def change_password(user_id: int, current_password: str, new_password: str) -> None:
    try:
        user = repository.get_user(user_id)
        if not user:
            raise InvalidCurrentPassword()
        try:
            matches = verify_password(current_password, user["password_hash"])
        except PasswordHashError as exc:
            logger.error("auth_password_change_hash_error user_id=%s error_type=%s", user_id, type(exc).__name__)
            raise InvalidCurrentPassword() from exc
        if not matches:
            raise InvalidCurrentPassword()
        new_hash = hash_password(new_password)
        if not repository.update_password_and_revoke_sessions(user_id, new_hash):
            raise InvalidCurrentPassword()
    except InvalidCurrentPassword:
        raise
    except Exception as exc:
        logger.error("auth_store_unavailable operation=change_password error_type=%s", type(exc).__name__)
        raise AccountStoreUnavailable() from exc


def list_users():
    try:
        return repository.list_users()
    except Exception as exc:
        logger.error("auth_store_unavailable operation=list_users error_type=%s", type(exc).__name__)
        raise AccountStoreUnavailable() from exc


def create_managed_user(username: str, password: str, role: str):
    try:
        return repository.create_managed_user(normalize_username(username), hash_password(password), role)
    except ValueError as exc:
        raise AccountConflict(str(exc)) from exc
    except Exception as exc:
        logger.error("auth_store_unavailable operation=create_user error_type=%s", type(exc).__name__)
        raise AccountStoreUnavailable() from exc


def set_user_role(user_id: int, role: str):
    try:
        if role not in {"learner", "admin"}:
            raise ValueError("只能设置为管理员或学习者，最高管理员身份不可转授")
        target = repository.get_user(user_id)
        if target is None:
            return None
        if target["username"].strip().casefold() == "leon" or target["role"] == "super_admin":
            raise ValueError("Leon 的最高管理员身份不可修改")
        return repository.update_user(user_id, role=role)
    except ValueError:
        raise
    except Exception as exc:
        logger.error("auth_store_unavailable operation=set_user_role error_type=%s", type(exc).__name__)
        raise AccountStoreUnavailable() from exc


def set_user_status(user_id: int, active: bool):
    try:
        target = repository.get_user(user_id)
        if target is None:
            return None
        if target["username"].strip().casefold() == "leon" or target["role"] == "super_admin":
            raise ValueError("不能停用最高管理员")
        return repository.update_user_status(user_id, active)
    except ValueError:
        raise
    except Exception as exc:
        logger.error("auth_store_unavailable operation=set_user_status error_type=%s", type(exc).__name__)
        raise AccountStoreUnavailable() from exc


def admin_set_user_gender(user_id: int, gender: str):
    try:
        target = repository.get_user(user_id)
        if target is None:
            return None
        if target["username"].strip().casefold() == "leon" or target["role"] == "super_admin":
            raise ValueError("Leon 的最高管理员身份与资料不可修改")
        return repository.admin_set_user_gender(user_id, gender)
    except ValueError:
        raise
    except Exception as exc:
        logger.error("auth_store_unavailable operation=admin_set_gender error_type=%s", type(exc).__name__)
        raise AccountStoreUnavailable() from exc


def admin_reset_password(user_id: int, new_password: str) -> bool:
    try:
        target = repository.get_user(user_id)
        if target is None:
            return False
        if target["username"].strip().casefold() == "leon" or target["role"] == "super_admin":
            raise ValueError("不能重置最高管理员密码")
        return repository.update_password_and_revoke_sessions(user_id, hash_password(new_password))
    except ValueError:
        raise
    except Exception as exc:
        logger.error("auth_store_unavailable operation=admin_reset_password error_type=%s", type(exc).__name__)
        raise AccountStoreUnavailable() from exc


def admin_revoke_sessions(user_id: int) -> bool:
    """Revoke every active session for one ordinary account."""
    try:
        target = repository.get_user(user_id)
        if target is None:
            return False
        if target["username"].strip().casefold() == "leon" or target["role"] == "super_admin":
            raise ValueError("不能撤销最高管理员账号的会话")
        repository.revoke_user_sessions(user_id)
        return True
    except ValueError:
        raise
    except Exception as exc:
        logger.error("auth_store_unavailable operation=admin_revoke_sessions error_type=%s", type(exc).__name__)
        raise AccountStoreUnavailable() from exc


def admin_delete_user(user_id: int) -> bool:
    try:
        target = repository.get_user(user_id)
        if target is None:
            return False
        if target["username"].strip().casefold() == "leon" or target["role"] == "super_admin":
            raise ValueError("不能删除最高管理员账号")
        return repository.delete_user_and_learning_data(user_id)
    except ValueError:
        raise
    except Exception as exc:
        logger.error("auth_store_unavailable operation=admin_delete_user error_type=%s", type(exc).__name__)
        raise AccountStoreUnavailable() from exc
