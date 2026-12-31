from getpass import getpass

from app import storage
from app.security import hash_password

ADMIN_USERNAME = "Leon"


def main():
    print("初始化 English Journey 最高管理员（使用本地 JSON 文件，不创建数据库）")
    print("用户名固定为：Leon")
    password = getpass("请输入你自己设定的初始密码（至少10位）: ")
    confirmation = getpass("再次输入初始密码: ")
    if password != confirmation:
        raise SystemExit("两次输入不一致，未作修改。")
    if len(password) < 10:
        raise SystemExit("密码至少需要10位，未作修改。")
    try:
        storage.create_owner_once(hash_password(password))
    except ValueError as exc:
        raise SystemExit(f"{exc}；未修改现有账号或密码。")
    print("完成：Leon 已设为唯一系统最高管理员。")
    print(f"账号信息仅保存在本地文件：{storage.store_path()}")
    print("密码只保存为 Argon2 哈希，不会写入项目文件或 GitHub。")


if __name__ == "__main__":
    main()
