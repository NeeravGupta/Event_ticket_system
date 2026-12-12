import pytest

EMAIL = "asha@example.com"


def register(client, password):
    return client.post(
        "/api/auth/register", json={"email": EMAIL, "password": password}
    )


def test_short_password_is_rejected(client):
    assert register(client, "short").status_code == 422


@pytest.mark.parametrize(
    "password",
    [
        "a" * 73,  # one byte too many for bcrypt
        "é" * 40,  # only 40 characters, but 80 bytes
    ],
)
def test_too_long_password_is_rejected_cleanly(client, password):
    assert register(client, password).status_code == 422


def test_password_of_exactly_72_bytes_is_accepted(client):
    assert register(client, "a" * 72).status_code == 201


def test_login_with_a_huge_password_is_just_a_failed_login(client):
    client.post("/api/auth/register", json={"email": EMAIL, "password": "secret123"})

    response = client.post(
        "/api/auth/login", json={"email": EMAIL, "password": "x" * 100}
    )

    assert response.status_code == 401
