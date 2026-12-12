"""Passwords, login tokens and access control."""
import os
from datetime import datetime, timedelta, timezone

import bcrypt
import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User

# Set SECRET_KEY in production. The default is only for local development.
SECRET_KEY = os.getenv("SECRET_KEY", "local-development-key-change-me-please")
ALGORITHM = "HS256"
TOKEN_LIFETIME = timedelta(hours=1)


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


MAX_PASSWORD_BYTES = 72  # bcrypt ignores or rejects anything longer


def verify_password(password: str, password_hash: str) -> bool:
    if len(password.encode()) > MAX_PASSWORD_BYTES:
        return False  # cannot match, and bcrypt would raise an error
    return bcrypt.checkpw(password.encode(), password_hash.encode())


def create_access_token(user_id: int) -> str:
    expires_at = datetime.now(timezone.utc) + TOKEN_LIFETIME
    return jwt.encode(
        {"sub": str(user_id), "exp": expires_at}, SECRET_KEY, algorithm=ALGORITHM
    )


bearer = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
    db: Session = Depends(get_db),
) -> User:
    """Return the logged-in user, or reject the request with 401."""
    unauthorised = HTTPException(status_code=401, detail="Please log in")
    if credentials is None:
        raise unauthorised
    try:
        payload = jwt.decode(
            credentials.credentials, SECRET_KEY, algorithms=[ALGORITHM]
        )
    except jwt.InvalidTokenError:  # forged, damaged or expired
        raise unauthorised
    user = db.get(User, int(payload["sub"]))
    if user is None:
        raise unauthorised
    return user


def require_admin(user: User = Depends(get_current_user)) -> User:
    if user.role != "admin":
        raise HTTPException(status_code=403, detail="Admins only")
    return user
