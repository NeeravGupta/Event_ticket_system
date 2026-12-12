from app import services

EVENT = {
    "event_code": "CON-001",
    "name": "Winter Concert",
    "venue": "City Hall",
    "category": "concert",
    "starts_at": "2030-01-15T18:00:00Z",
    "ticket_price": 500,
    "seats_available": 10,
}


def log_in(client, email, password):
    response = client.post(
        "/api/auth/login", json={"email": email, "password": password}
    )
    return {"Authorization": f"Bearer {response.json()['access_token']}"}


def test_create_admin_makes_a_working_admin(client, session_factory):
    with session_factory() as db:
        services.create_admin(db, "boss@example.com", "secret123")

    headers = log_in(client, "boss@example.com", "secret123")

    assert client.post("/api/events", json=EVENT, headers=headers).status_code == 201


def test_create_admin_promotes_an_existing_user_and_keeps_their_password(
    client, session_factory
):
    client.post(
        "/api/auth/register", json={"email": "boss@example.com", "password": "oldpass123"}
    )
    with session_factory() as db:
        services.create_admin(db, "boss@example.com", "ignored-new-password")

    headers = log_in(client, "boss@example.com", "oldpass123")

    assert client.post("/api/events", json=EVENT, headers=headers).status_code == 201
