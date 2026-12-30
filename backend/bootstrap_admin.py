from getpass import getpass
from sqlalchemy import select

from app.database import SessionLocal, User, create_schema
from app.security import hash_password

def main():
    create_schema()
    password = getpass("输入 Leon 的初始密码: ")
    confirmation = getpass("再次输入初始密码: ")
    if password != confirmation:
        raise SystemExit("两次输入不一致，未作修改。")
    if len(password) < 10:
        raise SystemExit("密码至少需要10位，未作修改。")
    db = SessionLocal()
    try:
        user = db.scalar(select(User).where(User.username == "Leon"))
        if user is None:
            user = User(username="Leon", password_hash=hash_password(password), role="super_admin", is_active=True)
            db.add(user)
        else:
            user.password_hash = hash_password(password)
            user.role = "super_admin"
            user.is_active = True
        db.commit()
        print("最高管理员 Leon 已初始化，密码以 Argon2 哈希保存。")
    finally:
        db.close()

if __name__ == "__main__":
    main()
