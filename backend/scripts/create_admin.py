"""Create the reserved first administrator account once.

Run from the backend directory with: python -m scripts.create_admin
The initial password is entered interactively and must be changed at first login.
"""

from getpass import getpass

from pwdlib import PasswordHash
from sqlalchemy import select

from app.db.session import SessionLocal
from app.models import LearnerProfile, User

ADMIN_USERNAME = "Leon"


def main() -> None:
    password = getpass("Leon 初始密码（历史约定为 123）：")
    confirmation = getpass("再次输入初始密码：")
    if not password or password != confirmation:
        raise SystemExit("密码为空或两次输入不一致，未创建账号。")
    if len(password) < 3:
        raise SystemExit("初始密码至少需要 3 个字符。")

    with SessionLocal() as db:
        existing = db.scalar(select(User).where(User.username == ADMIN_USERNAME))
        if existing is not None:
            raise SystemExit(
                "Leon 账号已存在。为避免覆盖现有账号或权限，请勿重复初始化。"
            )

        admin = User(
            username=ADMIN_USERNAME,
            password_hash=PasswordHash.recommended().hash(password),
            is_admin=True,
            role="super_admin",
            must_change_password=True,
            is_active=True,
        )
        admin.profile = LearnerProfile(display_name="Leon")
        db.add(admin)
        db.commit()

    print("Leon 最高权限管理员账号已创建。首次登录后必须立即修改密码。")


if __name__ == "__main__":
    main()
