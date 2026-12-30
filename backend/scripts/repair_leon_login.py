from __future__ import annotations

from datetime import datetime, timezone
from getpass import getpass
from pathlib import Path

from sqlalchemy import func, select

from app.core.security import hash_password, verify_password
from app.db.session import SessionLocal, engine
from app.models import LearnerProfile, User, UserSession


def main() -> None:
    password = getpass("请设置 Leon 的新密码（至少 10 位）：")
    confirmation = getpass("请再次输入新密码：")
    if len(password) < 10:
        raise SystemExit("密码至少需要 10 位，未修改数据库。")
    if password != confirmation:
        raise SystemExit("两次输入不一致，未修改数据库。")

    url = engine.url
    if url.get_backend_name() == "sqlite":
        database = url.database or ""
        database_label = (
            "SQLite 内存数据库"
            if database == ":memory:"
            else str(Path(database).expanduser().resolve())
        )
    else:
        database_label = f"{url.get_backend_name()} 数据库（连接凭据已隐藏）"

    print(f"当前后端实际连接的数据库：{database_label}")

    with SessionLocal() as db:
        user = db.scalar(select(User).where(func.lower(User.username) == "leon"))
        if user is None:
            user = User(
                username="Leon",
                password_hash=hash_password(password),
                is_admin=True,
                role="super_admin",
                must_change_password=False,
                is_active=True,
            )
            db.add(user)
            db.flush()
            print("未找到 Leon，已在当前数据库创建账号。")
        else:
            was_valid = verify_password(password, user.password_hash)
            user.password_hash = hash_password(password)
            user.is_admin = True
            user.role = "super_admin"
            user.must_change_password = False
            user.is_active = True
            print(
                "输入的新密码与原密码相同；已重新生成密码哈希。"
                if was_valid
                else "已更新 Leon 的密码哈希。"
            )

        profile = db.scalar(
            select(LearnerProfile).where(LearnerProfile.user_id == user.id)
        )
        if profile is None:
            db.add(LearnerProfile(user_id=user.id, display_name="Leon"))
            print("缺少个人资料，已补建；现有个人资料不会被覆盖。")

        now = datetime.now(timezone.utc)
        sessions = db.scalars(
            select(UserSession).where(
                UserSession.user_id == user.id,
                UserSession.revoked_at.is_(None),
            )
        ).all()
        for session in sessions:
            session.revoked_at = now
        db.commit()
        db.refresh(user)

        if not verify_password(password, user.password_hash):
            raise RuntimeError("密码写入后的校验失败。")

    print("修复完成：Leon 账号已启用，新密码校验通过。")
    print("请使用刚设置的密码登录 English Journey。")


if __name__ == "__main__":
    main()
