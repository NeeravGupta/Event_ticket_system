import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker

from app.database import Base, get_db
from app.main import app
from app.models import User


@pytest.fixture
def session_factory(tmp_path):
    """A fresh, temporary database for each test."""
    engine = create_engine(
        f"sqlite:///{tmp_path / 'test.db'}",
        connect_args={"check_same_thread": False},
    )
    Base.metadata.create_all(engine)
    yield sessionmaker(bind=engine)
    engine.dispose()


@pytest.fixture
def client(session_factory):
    """API client that uses the temporary database."""

    def override_get_db():
        with session_factory() as db:
            yield db

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


def _login(client, email):
    credentials = {"email": email, "password": "secret123"}
    client.post("/api/auth/register", json=credentials)
    token = client.post("/api/auth/login", json=credentials).json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def user_headers(client):
    return _login(client, "user@example.com")


@pytest.fixture
def admin_headers(client, session_factory):
    headers = _login(client, "admin@example.com")
    # The API cannot create admins, so promote this one directly in the database.
    with session_factory() as db:
        admin = db.scalar(select(User).where(User.email == "admin@example.com"))
        admin.role = "admin"
        db.commit()
    return headers


@pytest.fixture
def other_user_headers(client):
    """A second, different normal user."""
    return _login(client, "other@example.com")
