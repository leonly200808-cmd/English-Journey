"""HTTP boundary for the isolated authentication core."""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, Field
from ..dependencies import bearer_token, current_user, require_super_admin
from ..schemas import ChangePasswordInput, CreateUserInput, LoginInput, RegisterInput, UserOutput
from . import service

router = APIRouter()


def _raise_service_error(exc: Exception):
    if isinstance(exc, service.AccountStoreUnavailable):
        raise HTTPException(status_code=503, detail="账号数据暂时无法读取或保存。没有重置密码，请检查服务日志后再试。")
    if isinstance(exc, service.AccountConflict):
        raise HTTPException(status_code=409, detail=str(exc))
    raise exc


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


class AdminPasswordResetInput(BaseModel):
    new_password: str = Field(min_length=10, max_length=128)


class AdminGenderInput(BaseModel):
    gender: str = Field(pattern="^(male|female)$")


@router.patch("/api/admin/users/{user_id}/gender", response_model=UserOutput)
def admin_set_user_gender(user_id: int, payload: AdminGenderInput, _admin=Depends(require_super_admin)):
    try:
        result = service.admin_set_user_gender(user_id, payload.gender)
    except service.AccountStoreUnavailable as exc:
        _raise_service_error(exc)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    if result is None:
        raise HTTPException(status_code=404, detail="账号不存在")
    return result


@router.post("/api/admin/users/{user_id}/reset-password")
def admin_reset_user_password(user_id: int, payload: AdminPasswordResetInput, _admin=Depends(require_super_admin)):
    try:
        result = service.admin_reset_password(user_id, payload.new_password)
    except service.AccountStoreUnavailable as exc:
        _raise_service_error(exc)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    if not result:
        raise HTTPException(status_code=404, detail="账号不存在")
    return {"ok": True, "message": "密码已重置，该账号的所有旧登录会话已失效。"}


@router.post("/api/admin/users/{user_id}/revoke-sessions")
def admin_revoke_user_sessions(user_id: int, _admin=Depends(require_super_admin)):
    try:
        result = service.admin_revoke_sessions(user_id)
    except service.AccountStoreUnavailable as exc:
        _raise_service_error(exc)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    if not result:
        raise HTTPException(status_code=404, detail="账号不存在")
    return {"ok": True, "message": "该账号的所有登录会话已撤销。"}


@router.delete("/api/admin/users/{user_id}")
def admin_delete_user(user_id: int, _admin=Depends(require_super_admin)):
    try:
        result = service.admin_delete_user(user_id)
    except service.AccountStoreUnavailable as exc:
        _raise_service_error(exc)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    if not result:
        raise HTTPException(status_code=404, detail="账号不存在")
    return {"ok": True, "message": "账号及其关联学习数据已删除。"}
