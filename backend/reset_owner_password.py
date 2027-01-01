"""Safely reset the existing Leon owner password in the active account store.

Run from the repository root:
    backend/.venv/bin/python backend/reset_owner_password.py

This deliberately uses app.storage.store_path(), so USER_STORE_PATH is honored.
It never creates or replaces accounts and never edits learning records.
"""
from __future__ import annotations

from datetime import datetime
from getpass import getpass
import json
import os
from pathlib import Path
import shutil
from urllib.request import urlopen

from app import storage
from app.security import hash_password, verify_password


def reset_owner_password(new_password: str) -> Path:
    if len(new_password) < 10:
        raise ValueError("密码至少需要 10 位。")

    # This is the exact path used by the running API's storage module,
    # including the USER_STORE_PATH override.
    store_path = Path(storage.store_path()).expanduser()
    if not store_path.is_file():
        raise FileNotFoundError(f"当前账号存储文件不存在：{store_path}")

    original = json.loads(store_path.read_text(encoding="utf-8"))
    if not isinstance(original, dict) or not isinstance(original.get("users"), list):
        raise RuntimeError("账号文件结构异常，已停止操作。")

    owners = [
        user for user in original["users"]
        if isinstance(user, dict)
        and isinstance(user.get("username"), str)
        and user["username"].casefold() == "leon"
    ]
    if len(owners) != 1:
        raise RuntimeError(f"安全检查失败：当前账号库中 Leon 记录数为 {len(owners)}，要求恰好一条。")
    owner = owners[0]
    if owner.get("role") != "super_admin" or owner.get("is_active") is not True:
        raise RuntimeError("Leon 账号不是启用状态的最高管理员，已停止操作。")

    new_hash = hash_password(new_password)
    backup = store_path.with_name(
        f"{store_path.name}.backup-{datetime.now().strftime('%Y%m%d-%H%M%S-%f')}"
    )
    shutil.copy2(store_path, backup)

    try:
        # A forced password reset must invalidate every existing bearer session.
        # Keep the reset atomic with respect to the JSON store's in-process lock.
        if not storage.update_password_and_revoke_sessions(owner["id"], new_hash):
            raise RuntimeError("Leon 账号在重置过程中不存在，已停止操作。")
        persisted = storage.find_user("Leon")
        if (
            not persisted
            or persisted.get("id") != owner.get("id")
            or persisted.get("role") != "super_admin"
            or not verify_password(new_password, persisted.get("password_hash", ""))
        ):
            raise RuntimeError("写入后的密码验证失败。")

        # Confirm no other account or learning data was changed.
        after = json.loads(store_path.read_text(encoding="utf-8"))
        after_owners = [
            user for user in after["users"]
            if isinstance(user, dict)
            and isinstance(user.get("username"), str)
            and user["username"].casefold() == "leon"
        ]
        if len(after_owners) != 1:
            raise RuntimeError("写入后 Leon 账号记录数量异常。")
        for key, value in owner.items():
            if key != "password_hash" and after_owners[0].get(key) != value:
                raise RuntimeError(f"写入后 Leon 的非密码字段发生变化：{key}")
        before_without_hash = dict(original)
        after_without_hash = dict(after)
        before_without_hash["users"] = [
            {k: v for k, v in user.items() if not (
                isinstance(user, dict)
                and user.get("username", "").casefold() == "leon"
                and k == "password_hash"
            )}
            for user in original["users"]
        ]
        after_without_hash["users"] = [
            {k: v for k, v in user.items() if not (
                isinstance(user, dict)
                and user.get("username", "").casefold() == "leon"
                and k == "password_hash"
            )}
            for user in after["users"]
        ]
        # Password reset intentionally revokes Leon's sessions; all other data
        # (including other users and learning records) must remain byte-for-byte equivalent.
        before_without_hash["sessions"] = [
            session for session in before_without_hash.get("sessions", [])
            if session.get("user_id") != owner["id"]
        ]
        if before_without_hash != after_without_hash:
            raise RuntimeError("账号库中除 Leon 密码和其登录会话外的数据发生变化。")
        return backup
    except Exception:
        restore_tmp = store_path.with_name(store_path.name + ".restore.tmp")
        try:
            shutil.copy2(backup, restore_tmp)
            os.replace(restore_tmp, store_path)
        finally:
            if restore_tmp.exists():
                restore_tmp.unlink()
        raise


def bind_to_running_api_store() -> None:
    """Use the exact store path configured in the currently running local API."""
    try:
        with urlopen("http://127.0.0.1:8000/_local/account-store", timeout=5) as response:
            health = json.loads(response.read().decode("utf-8"))
    except Exception as exc:
        raise RuntimeError("无法读取本机运行中的后端健康状态；请先启动 English Journey。") from exc

    active_path = health.get("account_store_path")
    if not active_path:
        raise RuntimeError("后端未提供本机账号存储位置；请先更新并重启后端。")
    storage._STORE_PATH = Path(active_path).expanduser().resolve()
    if health.get("account_store_fingerprint") != storage.store_path_fingerprint():
        raise RuntimeError("账号文件位置校验不一致；没有修改任何数据。")


def main() -> int:
    try:
        bind_to_running_api_store()
    except Exception as exc:
        print(f"无法确认正在使用的账号文件：{exc}")
        return 1

    password = getpass("请输入 Leon 的新密码（至少10位，不会显示）：")
    confirmation = getpass("请再次输入新密码：")
    if password != confirmation:
        print("两次输入不一致，未修改任何数据。")
        return 1
    try:
        backup = reset_owner_password(password)
    except Exception as exc:
        print(f"密码重置失败：{exc}")
        return 1
    finally:
        password = ""
        confirmation = ""
    print("Leon 密码已安全重置，并已通过写入后验证。")
    print(f"原账号文件备份：{backup}")
    print("本次操作只修改了当前账号库中 Leon 的 password_hash。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
