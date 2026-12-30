from fastapi import Depends, Header, HTTPException

from . import storage


def bearer_token(authorization: str | None = Header(default=None)) -> str:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="请先登录")
    return authorization[7:]


def current_user(token: str = Depends(bearer_token)):
    user = storage.resolve_session(token)
    if user is None:
        raise HTTPException(status_code=401, detail="登录已失效，请重新登录")
    return {key: user[key] for key in ("id", "username", "role", "is_active")}


def require_super_admin(user=Depends(current_user)):
    if user["username"] != "Leon" or user["role"] != "super_admin" or not user["is_active"]:
        raise HTTPException(status_code=403, detail="只有 Leon 最高管理员可以执行此操作")
    return user
