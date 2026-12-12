import pytest
from sqlalchemy import select

from app import services
from app.models import Event, User

EVENT = {
    "event_code": "CON-001",
    "name": "Winter Concert",
    "venue": "City Hall",
    "category": "concert",
    "starts_at": "2030-01-15T18:00:00Z",
    "ticket_price": 500,
    "seats_available": 10,
}


def create_event(client, headers, **changes):
    response = client.post("/api/events", json={**EVENT, **changes}, headers=headers)
    return response.json()["id"]


def seats_left(client, headers, event_id):
    events = client.get("/api/events", headers=headers).json()
    return next(e for e in events if e["id"] == event_id)["seats_available"]


def book(client, headers, event_id, tickets):
    return client.post(
        f"/api/events/{event_id}/book", json={"tickets": tickets}, headers=headers
    )


# ---- booking ------------------------------------------------------------------


def test_booking_records_details_and_reduces_seats(client, admin_headers, user_headers):
    event_id = create_event(client, admin_headers)

    response = book(client, user_headers, event_id, 2)

    assert response.status_code == 201
    booking = response.json()
    assert booking["event_id"] == event_id
    assert booking["tickets"] == 2
    assert booking["total_price"] == 1000  # 500 x 2
    assert booking["status"] == "confirmed"
    assert booking["booked_at"]
    assert seats_left(client, user_headers, event_id) == 8


def test_booking_requires_login(client, admin_headers):
    event_id = create_event(client, admin_headers)

    response = client.post(f"/api/events/{event_id}/book", json={"tickets": 1})

    assert response.status_code == 401


@pytest.mark.parametrize("tickets", [0, -3, 1.5, "two", True])
def test_invalid_ticket_count_is_rejected_and_seats_unchanged(
    client, admin_headers, user_headers, tickets
):
    event_id = create_event(client, admin_headers)

    response = book(client, user_headers, event_id, tickets)

    assert response.status_code == 422
    assert seats_left(client, user_headers, event_id) == 10


def test_cannot_book_more_than_available_seats(client, admin_headers, user_headers):
    event_id = create_event(client, admin_headers)

    response = book(client, user_headers, event_id, 11)

    assert response.status_code == 409
    assert seats_left(client, user_headers, event_id) == 10


def test_can_book_the_last_seats_then_event_is_sold_out(
    client, admin_headers, user_headers
):
    event_id = create_event(client, admin_headers)

    assert book(client, user_headers, event_id, 10).status_code == 201
    assert seats_left(client, user_headers, event_id) == 0
    assert book(client, user_headers, event_id, 1).status_code == 409


def test_cannot_book_an_event_that_has_started(client, admin_headers, user_headers):
    event_id = create_event(client, admin_headers, starts_at="2020-01-01T10:00:00Z")

    response = book(client, user_headers, event_id, 1)

    assert response.status_code == 409


def test_booking_unknown_event_returns_404(client, user_headers):
    assert book(client, user_headers, 999, 1).status_code == 404


def test_booking_uses_current_seat_count_not_a_stale_read(
    client, session_factory, admin_headers, user_headers
):
    """Two buyers race for the last seats: the second must lose, not oversell."""
    event_id = create_event(client, admin_headers)
    with session_factory() as slow, session_factory() as fast:
        user_id = fast.scalar(select(User.id).where(User.email == "user@example.com"))
        slow.get(Event, event_id)  # `slow` now remembers 10 seats, as if mid-request

        services.book_tickets(fast, user_id, event_id, 6)  # `fast` takes 6 first

        with pytest.raises(services.NotEnoughSeats):
            services.book_tickets(slow, user_id, event_id, 6)

    assert seats_left(client, user_headers, event_id) == 4


# ---- adding seats -------------------------------------------------------------


def test_admin_can_add_seats(client, admin_headers):
    event_id = create_event(client, admin_headers)

    response = client.post(
        f"/api/events/{event_id}/add-seats", json={"seats": 50}, headers=admin_headers
    )

    assert response.status_code == 200
    assert response.json()["seats_available"] == 60


def test_normal_user_cannot_add_seats(client, admin_headers, user_headers):
    event_id = create_event(client, admin_headers)

    response = client.post(
        f"/api/events/{event_id}/add-seats", json={"seats": 50}, headers=user_headers
    )

    assert response.status_code == 403


@pytest.mark.parametrize("seats", [0, -5, 2.5])
def test_add_seats_rejects_invalid_numbers(client, admin_headers, seats):
    event_id = create_event(client, admin_headers)

    response = client.post(
        f"/api/events/{event_id}/add-seats", json={"seats": seats}, headers=admin_headers
    )

    assert response.status_code == 422


def test_add_seats_to_unknown_event_returns_404(client, admin_headers):
    response = client.post(
        "/api/events/999/add-seats", json={"seats": 5}, headers=admin_headers
    )

    assert response.status_code == 404
