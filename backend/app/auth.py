"""Password security and login tokens."""
import os
from datetime import datetime, timedelta, timezone

import bcrypt
import jwt

# Set SECRET_KEY in production. The default is only for local development.
SECRET_KEY = os.getenv("SECRET_KEY", "local-development-key-change-me-please")
ALGORITHM = "HS256"
TOKEN_LIFETIME = timedelta(hours=1)


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


def verify_password(password: str, password_hash: str) -> bool:
    return bcrypt.checkpw(password.encode(), password_hash.encode())


def create_access_token(user_id: int) -> str:
    expires_at = datetime.now(timezone.utc) + TOKEN_LIFETIME
    return jwt.encode(
        {"sub": str(user_id), "exp": expires_at}, SECRET_KEY, algorithm=ALGORITHM
    )
