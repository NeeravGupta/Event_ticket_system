from datetime import datetime, timedelta, timezone

import jwt
from sqlalchemy import select

from app.auth import ALGORITHM, SECRET_KEY
from app.models import User

PROTECTED_URL = "/api/events"


def bearer(token):
    return {"Authorization": f"Bearer {token}"}


def make_token(user_id, key=SECRET_KEY, lifetime=timedelta(hours=1)):
    expires_at = datetime.now(timezone.utc) + lifetime
    return jwt.encode({"sub": str(user_id), "exp": expires_at}, key, algorithm=ALGORITHM)


def test_garbage_token_is_rejected(client):
    response = client.get(PROTECTED_URL, headers=bearer("not-a-real-token"))

    assert response.status_code == 401


def test_token_signed_with_another_key_is_rejected(client, user_headers):
    forged = make_token(1, key="an-attackers-guess-of-the-key-0123456789")

    response = client.get(PROTECTED_URL, headers=bearer(forged))

    assert response.status_code == 401


def test_expired_token_is_rejected(client, user_headers):
    expired = make_token(1, lifetime=timedelta(seconds=-1))

    response = client.get(PROTECTED_URL, headers=bearer(expired))

    assert response.status_code == 401


def test_valid_token_works_until_its_user_is_deleted(
    client, session_factory, user_headers
):
    assert client.get(PROTECTED_URL, headers=user_headers).status_code == 200

    with session_factory() as db:
        user = db.scalar(select(User).where(User.email == "user@example.com"))
        db.delete(user)
        db.commit()

    assert client.get(PROTECTED_URL, headers=user_headers).status_code == 401
