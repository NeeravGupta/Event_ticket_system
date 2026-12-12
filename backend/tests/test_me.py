def test_me_returns_the_logged_in_users_profile(client, user_headers):
    response = client.get("/api/auth/me", headers=user_headers)

    assert response.status_code == 200
    assert response.json()["email"] == "user@example.com"
    assert response.json()["role"] == "user"
    assert "password" not in response.text


def test_me_shows_admin_role(client, admin_headers):
    response = client.get("/api/auth/me", headers=admin_headers)

    assert response.json()["role"] == "admin"


def test_me_requires_login(client):
    assert client.get("/api/auth/me").status_code == 401
