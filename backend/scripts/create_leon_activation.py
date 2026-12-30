"""Issue a one-time activation code for the existing Leon owner account.

Run from backend/: python -m scripts.create_leon_activation
The code is printed only in this local terminal and expires after 15 minutes.
"""

from datetime import datetime, timedelta, timezone
import secrets

from alembic import command
from alembic.config import Config
from sqlalchemy import func, select, update

from app.core.security import hash_session_token
from app.db.session import SessionLocal
from app.models import LeonActivation, User


def main() -> None:
    # Apply the new activation-table migration before issuing a code.
    command.upgrade(Config("alembic.ini"), "head")
    code = secrets.token_urlsafe(24)
    now = datetime.now(timezone.utc)
    expires_at = now + timedelta(minutes=15)

    with SessionLocal() as db:
        owner = db.scalar(select(User).where(func.lower(User.username) == "leon"))
        if owner is None:
            raise SystemExit("数据库中不存在 Leon 账号。为避免创建错误账号，已停止。")
        if owner.role != "super_admin" or not owner.is_active:
            raise SystemExit("Leon 账号不是有效的最高权限管理员，已停止。")

        db.execute(
            update(LeonActivation)
            .where(LeonActivation.used_at.is_(None))
            .values(used_at=now)
        )
        db.add(LeonActivation(token_hash=hash_session_token(code), expires_at=expires_at))
        db.commit()

    print("\\nLeon 一次性激活码（15 分钟内有效，只能使用一次）：")
    print(code)
    print("\\n请在 iPhone 的 English Journey 登录页选择「首次激活 Leon」，输入此代码并设置你自己的新密码。")
    print("不要把激活码发给任何人。")


if __name__ == "__main__":
    main()
