from fastapi import Depends, FastAPI, Header, HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from .database import LoginSession, User, create_schema, create_session, token_digest
from .dependencies import current_user, get_db, require_super_admin
from .schemas import ChangePasswordInput, CreateUserInput, LoginInput, UserOutput
from .security import hash_password, verify_password

app = FastAPI(title="English Journey API", version="0.2.0")

@app.on_event("startup")
def startup():
    create_schema()

@app.get("/api/health")
def health():
    return {"status": "ok", "app": "English Journey"}

@app.post("/api/auth/login")
def login(payload: LoginInput, db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(func.lower(User.username) == payload.username.lower()))
    if not user or not user.is_active or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=401, detail="用户名或密码不正确")
    token = create_session(db, user)
    db.commit()
    return {"access_token": token, "token_type": "bearer", "user": UserOutput.model_validate(user)}

@app.get("/api/auth/me", response_model=UserOutput)
def me(user=Depends(current_user)):
    return user

@app.post("/api/auth/logout")
def logout(authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="请先登录")
    db.query(LoginSession).filter(LoginSession.token_hash == token_digest(authorization[7:])).delete()
    db.commit()
    return {"ok": True}

@app.post("/api/auth/change-password")
def change_password(payload: ChangePasswordInput, user=Depends(current_user), db: Session = Depends(get_db)):
    if not verify_password(payload.current_password, user.password_hash):
        raise HTTPException(status_code=400, detail="当前密码不正确")
    user.password_hash = hash_password(payload.new_password)
    db.query(LoginSession).filter(LoginSession.user_id == user.id).delete()
    db.commit()
    return {"ok": True, "message": "密码已修改，请重新登录"}

@app.get("/api/admin/users", response_model=list[UserOutput])
def list_users(db: Session = Depends(get_db), _admin=Depends(require_super_admin)):
    return list(db.scalars(select(User).order_by(User.id)))

@app.post("/api/admin/users", response_model=UserOutput)
def create_user(payload: CreateUserInput, db: Session = Depends(get_db), _admin=Depends(require_super_admin)):
    if payload.username.lower() == "leon":
        raise HTTPException(status_code=400, detail="Leon 是系统最高管理员保留账号")
    if db.scalar(select(User).where(func.lower(User.username) == payload.username.lower())):
        raise HTTPException(status_code=409, detail="用户名已存在")
    user = User(username=payload.username, password_hash=hash_password(payload.password), role=payload.role)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user

@app.patch("/api/admin/users/{user_id}/role", response_model=UserOutput)
def set_user_role(user_id: int, role: str, db: Session = Depends(get_db), _admin=Depends(require_super_admin)):
    if role not in {"learner", "admin"}:
        raise HTTPException(status_code=400, detail="只能设置为管理员或学习者，最高管理员身份不可转授")
    target = db.get(User, user_id)
    if target is None:
        raise HTTPException(status_code=404, detail="账号不存在")
    if target.username.lower() == "leon" or target.role == "super_admin":
        raise HTTPException(status_code=400, detail="Leon 的最高管理员身份不可修改")
    target.role = role
    db.commit()
    db.refresh(target)
    return target

@app.patch("/api/admin/users/{user_id}/status", response_model=UserOutput)
def set_user_status(user_id: int, active: bool, db: Session = Depends(get_db), _admin=Depends(require_super_admin)):
    target = db.get(User, user_id)
    if target is None:
        raise HTTPException(status_code=404, detail="账号不存在")
    if target.username.lower() == "leon" or target.role == "super_admin":
        raise HTTPException(status_code=400, detail="不能停用最高管理员")
    target.is_active = active
    if not active:
        db.query(LoginSession).filter(LoginSession.user_id == target.id).delete()
    db.commit()
    db.refresh(target)
    return target
