from fastapi import Depends, Header, HTTPException
from sqlalchemy.orm import Session

from .database import SessionLocal, resolve_session

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def bearer_token(authorization: str | None = Header(default=None)) -> str:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="请先登录")
    return authorization[7:]

def current_user(token: str = Depends(bearer_token), db: Session = Depends(get_db)):
    user = resolve_session(db, token)
    if user is None:
        raise HTTPException(status_code=401, detail="登录已失效，请重新登录")
    return user

def require_super_admin(user=Depends(current_user)):
    if user.role != "super_admin":
        raise HTTPException(status_code=403, detail="需要最高管理员权限")
    return user
