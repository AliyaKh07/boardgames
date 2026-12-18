import hashlib
import secrets

from fastapi.params import Depends
from fastapi.responses import Response
from sqlalchemy import select
from sqlalchemy.orm import Session
from starlette.requests import Request

from app.database import get_db
from app.models.sessions import Sessions
from app.models.users import Users


def hash_password(password: str):
    return hashlib.sha256(password.encode()).hexdigest()


def check_credentials(db: Session, username: str, password: str) -> Users | None:
    user = db.scalar(select(Users).where(Users.username == username))
    if user is None:
        return None
    if user.password != hash_password(password):
        return None
    return user


def register_user(db: Session, username: str, password: str) -> Users | None:
    existing = db.scalar(select(Users).where(Users.username == username))
    if existing is not None:
        return None
    user = Users(username=username, password=hash_password(password), role="user")
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def login_user(db: Session, response: Response, user: Users):
    session_id = secrets.token_hex(16)
    db.add(Sessions(session_id=session_id, user_id=user.id))
    response.set_cookie("session_id", session_id)
    db.commit()
    return session_id


def get_current_user(
    request: Request,
    db: Session = Depends(get_db),
):
    session_id = request.cookies.get("session_id")
    if not session_id:
        return None
    session = db.scalar(select(Sessions).where(Sessions.session_id == session_id))
    if not session:
        return None
    return session.user


def logout_user(db: Session, response: Response, request: Request):
    session_id = request.cookies.get("session_id")
    if session_id is not None:
        session = db.scalar(select(Sessions).where(Sessions.session_id == session_id))
        if session is not None:
            db.delete(session)
            db.commit()
    response.delete_cookie("session_id")
