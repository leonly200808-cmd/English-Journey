"""HTTP boundary for the isolated authentication core."""
from __future__ import annotations

import ipaddress
from urllib.parse import urlsplit

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, Field

from ..dependencies import bearer_token, current_user, require_super_admin
from ..schemas import ChangePasswordInput, CreateUserInput, LoginInput, RegisterInput, UserOutput
from . import service

router = APIRouter()


class BootstrapOwnerInput(BaseModel):
    password: str = Field(min_length=10, max_length=128)
    confirmation: str = Field(min_length=10, max_length=128)


def _is_loopback_host(host: str | None) -> bool:
    if not host:
        return False
    normalized = host.casefold().rstrip(".")
    if normalized == "localhost":
        return True
    try:
        return ipaddress.ip_address(normalized).is_loopback
    except ValueError:
        return False


def _raise_service_error(exc: Exception):
    if isinstance(exc, service.AccountStoreUnavailable):
        raise HTTPException(status_code=503, detail="账号数据暂时无法读取或保存。没有重置密码，请检查服务日志后再试。")
    if isinstance(exc, service.AccountConflict):
        raise HTTPException(status_code=409, detail=str(exc))
    raise exc


@router.get("/api/auth/setup-status")
def setup_status():
    try:
        return {"setup_required": service.repository.find_user("Leon") is None}
    except Exception as exc:
        _raise_service_error(service.AccountStoreUnavailable() if not isinstance(exc, service.AccountStoreUnavailable) else exc)


@router.post("/api/auth/bootstrap")
def bootstrap_owner(payload: BootstrapOwnerInput, request: Request):
    client_host = request.client.host if request.client else None
    try:
        host_header = urlsplit(f"//{request.headers.get('host', '')}").hostname
        origin = request.headers.get("origin")
        origin_parts = urlsplit(origin) if origin else None
        origin_host = origin_parts.hostname if origin_parts else None
        origin_scheme = origin_parts.scheme if origin_parts else None
    except ValueError:
        raise HTTPException(status_code=403, detail="首次初始化只能在运行服务的 Mac 本机浏览器完成。")
    if not _is_loopback_host(client_host) or not _is_loopback_host(host_header) or not (_is_loopback_host(origin_host) and origin_scheme in {"http", "https"}):
        raise HTTPException(status_code=403, detail="首次初始化只能在运行服务的 Mac 本机浏览器完成。")
    if payload.password != payload.confirmation:
        raise HTTPException(status_code=422, detail="两次输入的密码不一致")
    try:
        result = service.bootstrap_owner(payload.password)
        result["user"] = UserOutput.model_validate(result["user"])
        return result
    except (service.AccountConflict, service.AccountStoreUnavailable) as exc:
        _raise_service_error(exc)


@router.post("/api/auth/register", response_model=UserOutput, status_code=201)
def register(payload: RegisterInput):
    try:
        return service.register_learner(payload.username, payload.password)
    except service.AccountConflict as exc:
        raise HTTPException(status_code=409, detail=str(exc))
    except service.AccountStoreUnavailable:
        raise HTTPException(status_code=503, detail="账号数据暂时无法保存。现有账号数据没有被重置，请检查服务日志后再试。")


@router.post("/api/auth/login")
def login(payload: LoginInput, request: Request):
    client_host = request.client.host if request.client else "unknown"
    request_id = getattr(request.state, "request_id", "-")
    try:
        return service.authenticate(payload.username, payload.password, client_host, request_id)
    except service.LoginRateLimited:
        raise HTTPException(status_code=429, detail="登录尝试次数过多，请 15 分钟后再试。")
    except service.InvalidCredentials:
        raise HTTPException(status_code=401, detail="用户名或密码不正确")
    except service.AccountStoreUnavailable:
        raise HTTPException(status_code=503, detail="账号数据暂时无法读取或创建登录会话。没有重置密码，请检查服务日志后再试。")


@router.get("/api/auth/me", response_model=UserOutput)
def me(user=Depends(current_user)):
    return user


@router.post("/api/auth/logout")
def logout(token: str = Depends(bearer_token)):
    try:
        service.logout(token)
    except service.AccountStoreUnavailable as exc:
        _raise_service_error(exc)
    return {"ok": True}


@router.post("/api/auth/change-password")
def change_password(payload: ChangePasswordInput, user=Depends(current_user)):
    try:
        service.change_password(user["id"], payload.current_password, payload.new_password)
    except service.InvalidCurrentPassword:
        raise HTTPException(status_code=400, detail="当前密码不正确")
    except service.AccountStoreUnavailable as exc:
        _raise_service_error(exc)
    return {"ok": True, "message": "密码已修改，请重新登录"}


@router.get("/api/admin/users", response_model=list[UserOutput])
def list_users(_admin=Depends(require_super_admin)):
    try:
        return service.list_users()
    except service.AccountStoreUnavailable as exc:
        _raise_service_error(exc)


@router.post("/api/admin/users", response_model=UserOutput)
def create_user(payload: CreateUserInput, _admin=Depends(require_super_admin)):
    try:
        return service.create_managed_user(payload.username, payload.password, payload.role)
    except (service.AccountConflict, service.AccountStoreUnavailable) as exc:
        _raise_service_error(exc)


@router.patch("/api/admin/users/{user_id}/role", response_model=UserOutput)
def set_user_role(user_id: int, role: str, _admin=Depends(require_super_admin)):
    try:
        result = service.set_user_role(user_id, role)
    except service.AccountStoreUnavailable as exc:
        _raise_service_error(exc)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    if result is None:
        raise HTTPException(status_code=404, detail="账号不存在")
    return result


@router.patch("/api/admin/users/{user_id}/status", response_model=UserOutput)
def set_user_status(user_id: int, active: bool, _admin=Depends(require_super_admin)):
    try:
        result = service.set_user_status(user_id, active)
    except service.AccountStoreUnavailable as exc:
        _raise_service_error(exc)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    if result is None:
        raise HTTPException(status_code=404, detail="账号不存在")
    return result
