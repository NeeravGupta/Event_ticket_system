import pytest

EVENT = {
    "event_code": "CON-001",
    "name": "Winter Concert",
    "venue": "City Hall",
    "category": "concert",
    "starts_at": "2030-01-15T18:00:00Z",
    "ticket_price": 500,
    "seats_available": 100,
}


def create_event(client, headers, **changes):
    response = client.post("/api/events", json={**EVENT, **changes}, headers=headers)
    return response.json()["id"]


# ---- validation when creating -------------------------------------------------


@pytest.mark.parametrize(
    "bad_values",
    [
        {"name": "   "},
        {"event_code": ""},
        {"ticket_price": -1},
        {"seats_available": -5},
    ],
)
def test_create_rejects_invalid_values(client, admin_headers, bad_values):
    response = client.post(
        "/api/events", json={**EVENT, **bad_values}, headers=admin_headers
    )

    assert response.status_code == 422


# ---- update -------------------------------------------------------------------


def test_admin_can_update_event(client, admin_headers):
    event_id = create_event(client, admin_headers)

    response = client.put(
        f"/api/events/{event_id}",
        json={**EVENT, "name": "Spring Concert", "ticket_price": 650},
        headers=admin_headers,
    )

    assert response.status_code == 200
    assert response.json()["name"] == "Spring Concert"
    assert response.json()["ticket_price"] == 650


def test_update_can_keep_the_events_own_code(client, admin_headers):
    event_id = create_event(client, admin_headers)

    response = client.put(
        f"/api/events/{event_id}", json=EVENT, headers=admin_headers
    )

    assert response.status_code == 200


def test_update_rejects_code_used_by_another_event(client, admin_headers):
    create_event(client, admin_headers)
    other_id = create_event(client, admin_headers, event_code="CON-002")

    response = client.put(
        f"/api/events/{other_id}", json=EVENT, headers=admin_headers
    )

    assert response.status_code == 409


def test_update_never_changes_seats(client, admin_headers):
    """Seats change only through bookings and add-seats, never a plain edit."""
    event_id = create_event(client, admin_headers)

    response = client.put(
        f"/api/events/{event_id}",
        json={**EVENT, "seats_available": 5},
        headers=admin_headers,
    )

    assert response.json()["seats_available"] == 100


def test_update_unknown_event_returns_404(client, admin_headers):
    response = client.put("/api/events/999", json=EVENT, headers=admin_headers)

    assert response.status_code == 404


def test_normal_user_cannot_update_event(client, admin_headers, user_headers):
    event_id = create_event(client, admin_headers)

    response = client.put(
        f"/api/events/{event_id}", json=EVENT, headers=user_headers
    )

    assert response.status_code == 403


# ---- delete -------------------------------------------------------------------


def test_admin_can_delete_event(client, admin_headers):
    event_id = create_event(client, admin_headers)

    response = client.delete(f"/api/events/{event_id}", headers=admin_headers)

    assert response.status_code == 204
    assert client.get("/api/events", headers=admin_headers).json() == []


def test_delete_unknown_event_returns_404(client, admin_headers):
    response = client.delete("/api/events/999", headers=admin_headers)

    assert response.status_code == 404


def test_normal_user_cannot_delete_event(client, admin_headers, user_headers):
    event_id = create_event(client, admin_headers)

    response = client.delete(f"/api/events/{event_id}", headers=user_headers)

    assert response.status_code == 403
