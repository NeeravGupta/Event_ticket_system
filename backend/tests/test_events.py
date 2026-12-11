EVENT = {
    "event_code": "CON-001",
    "name": "Winter Concert",
    "venue": "City Hall",
    "category": "concert",
    "starts_at": "2030-01-15T18:00:00Z",
    "ticket_price": 500,
    "seats_available": 100,
}


def test_admin_can_create_event(client, admin_headers):
    response = client.post("/api/events", json=EVENT, headers=admin_headers)

    assert response.status_code == 201
    assert response.json()["id"]
    assert response.json()["event_code"] == "CON-001"


def test_normal_user_cannot_create_event(client, user_headers):
    response = client.post("/api/events", json=EVENT, headers=user_headers)

    assert response.status_code == 403


def test_create_event_requires_login(client):
    response = client.post("/api/events", json=EVENT)

    assert response.status_code == 401


def test_duplicate_event_code_is_rejected(client, admin_headers):
    client.post("/api/events", json=EVENT, headers=admin_headers)

    response = client.post("/api/events", json=EVENT, headers=admin_headers)

    assert response.status_code == 409
