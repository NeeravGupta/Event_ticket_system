USER = {"email": "asha@example.com", "password": "secret123"}


def test_register_creates_user_without_exposing_password(client):
    response = client.post("/api/auth/register", json=USER)

    assert response.status_code == 201
    assert response.json()["email"] == USER["email"]
    assert "password" not in response.json()


def test_register_rejects_duplicate_email(client):
    client.post("/api/auth/register", json=USER)

    response = client.post("/api/auth/register", json=USER)

    assert response.status_code == 409


def test_register_cannot_choose_admin_role(client):
    response = client.post("/api/auth/register", json={**USER, "role": "admin"})

    assert response.status_code == 201
    assert response.json()["role"] == "user"
    
    

def test_login_returns_token(client):
    client.post("/api/auth/register", json=USER)

    response = client.post("/api/auth/login", json=USER)

    assert response.status_code == 200
    assert response.json()["token_type"] == "bearer"
    assert response.json()["access_token"]


def test_login_rejects_wrong_password(client):
    client.post("/api/auth/register", json=USER)

    response = client.post("/api/auth/login", json={**USER, "password": "wrong-pass"})

    assert response.status_code == 401


def test_login_rejects_unknown_email(client):
    response = client.post("/api/auth/login", json=USER)

    assert response.status_code == 401
