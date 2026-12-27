
import secrets
import hashlib

from datetime import datetime, timedelta, timezone

from pwdlib import PasswordHash

from fastapi import HTTPException, Cookie, Depends
from sqlalchemy.orm import Session

from app.repositories import (
    SessionLocal,
    create_session,
    get_session_by_token,
    get_user_by_id,
    delete_session
)

from app.config import settings


password_hash = PasswordHash.recommended()


def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()


# -------------------------
# PASSWORD OPERATIONS
# -------------------------

def hash_password(password: str):
    return password_hash.hash(password)


def verify_password(password: str, hashed_password: str):
    return password_hash.verify(password, hashed_password)


# -------------------------
# SESSION OPERATIONS
# -------------------------

def generate_session_token():
    return secrets.token_urlsafe(32)


def hash_session_token(token: str):
    return hashlib.sha256(
        token.encode("utf-8")
    ).hexdigest()


def create_user_session(db: Session, user):
    token = generate_session_token()

    token_hash = hash_session_token(token)

    expires_at = datetime.now(timezone.utc) + timedelta(
        hours=settings.SESSION_EXPIRE_HOURS
    )

    create_session(
        db=db,
        user_id=user.id,
        token_hash=token_hash,
        expires_at=expires_at
    )

    return token


# -------------------------
# CURRENT USER VALIDATION
# -------------------------

def get_current_user(
    session_id: str | None = Cookie(default=None),
    db: Session = Depends(get_db)
):
    if not session_id:
        raise HTTPException(
            status_code=401,
            detail="Not authenticated"
        )

    token_hash = hash_session_token(session_id)

    session = get_session_by_token(
        db,
        token_hash
    )

    if not session:
        raise HTTPException(
            status_code=401,
            detail="Invalid session"
        )

    expires_at = session.expires_at

    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(
            tzinfo=timezone.utc
        )

    if expires_at <= datetime.now(timezone.utc):
        delete_session(db, token_hash)

        raise HTTPException(
            status_code=401,
            detail="Session expired"
        )

    user = get_user_by_id(
        db,
        session.user_id
    )

    if not user:
        raise HTTPException(
            status_code=401,
            detail="User not found"
        )

    return user
