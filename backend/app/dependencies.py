from fastapi import Depends, Header, HTTPException

from .auth import service as auth_service


def bearer_token(authorization: str | None = Header(default=None)) -> str:
    if not authorization:
        raise HTTPException(status_code=401, detail="请先登录")
    parts = authorization.strip().split()
    if len(parts) != 2 or parts[0].casefold() != "bearer" or not parts[1]:
        raise HTTPException(status_code=401, detail="登录凭证格式不正确")
    return parts[1]


def current_user(token: str = Depends(bearer_token)):
    try:
        user = auth_service.resolve_session(token)
    except auth_service.AccountStoreUnavailable:
        raise HTTPException(status_code=503, detail="账号数据暂时无法读取，请检查服务日志后再试。")
    if user is None:
        raise HTTPException(status_code=401, detail="登录已失效，请重新登录")
    return {key: user[key] for key in ("id", "username", "role", "is_active")}


def require_super_admin(user=Depends(current_user)):
    if user["username"].strip().casefold() != "leon" or user["role"] != "super_admin" or not user["is_active"]:
        raise HTTPException(status_code=403, detail="只有 Leon 最高管理员可以执行此操作")
    return user
