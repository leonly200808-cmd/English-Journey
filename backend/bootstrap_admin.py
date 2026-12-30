from getpass import getpass
from sqlalchemy import func, select

from app.database import SessionLocal, User, create_schema
from app.security import hash_password

ADMIN_USERNAME = "Leon"

def main():
    create_schema()
    print("初始化 English Journey 最高管理员")
    print("用户名固定为：Leon")
    password = getpass("请输入初始密码（请使用你确定的 1234567890）: ")
    confirmation = getpass("再次输入初始密码: ")
    if password != confirmation:
        raise SystemExit("两次输入不一致，未作修改。")
    if len(password) < 10:
        raise SystemExit("密码至少需要10位，未作修改。")
    db = SessionLocal()
    try:
        user = db.scalar(select(User).where(func.lower(User.username) == ADMIN_USERNAME.lower()))
        if user is None:
            user = User(username=ADMIN_USERNAME, password_hash=hash_password(password), role="super_admin", is_active=True)
            db.add(user)
        else:
            # Re-running bootstrap intentionally restores the owner's top-level access.
            user.username = ADMIN_USERNAME
            user.password_hash = hash_password(password)
            user.role = "super_admin"
            user.is_active = True
        db.commit()
        print("完成：Leon 已设为唯一系统最高管理员。")
        print("密码只保存为 Argon2 哈希，不会写入项目文件。")
    finally:
        db.close()

if __name__ == "__main__":
    main()
