import pytest
from sqlalchemy import select

from app import services
from app.models import User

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


def book(client, headers, event_id, tickets=1):
    return client.post(
        f"/api/events/{event_id}/book", json={"tickets": tickets}, headers=headers
    )


def cancel(client, headers, booking_id):
    return client.post(f"/api/bookings/{booking_id}/cancel", headers=headers)


def my_bookings(client, headers):
    return client.get("/api/bookings/me", headers=headers).json()


# ---- my bookings --------------------------------------------------------------


def test_my_bookings_lists_only_my_bookings(
    client, admin_headers, user_headers, other_user_headers
):
    event_id = create_event(client, admin_headers)
    book(client, user_headers, event_id, 2)

    mine = my_bookings(client, user_headers)

    assert len(mine) == 1
    assert mine[0]["event_name"] == "Winter Concert"
    assert mine[0]["tickets"] == 2
    assert mine[0]["can_cancel"] is True
    assert my_bookings(client, other_user_headers) == []


def test_my_bookings_requires_login(client):
    assert client.get("/api/bookings/me").status_code == 401


def test_my_bookings_shows_newest_first(client, admin_headers, user_headers):
    event_id = create_event(client, admin_headers)
    first = book(client, user_headers, event_id).json()["id"]
    second = book(client, user_headers, event_id).json()["id"]

    ids = [b["id"] for b in my_bookings(client, user_headers)]

    assert ids == [second, first]


def test_booking_keeps_its_price_when_event_price_changes(
    client, admin_headers, user_headers
):
    event_id = create_event(client, admin_headers)
    book(client, user_headers, event_id, 2)

    client.put(
        f"/api/events/{event_id}",
        json={**EVENT, "ticket_price": 900},
        headers=admin_headers,
    )

    assert my_bookings(client, user_headers)[0]["total_price"] == 1000


# ---- cancelling ---------------------------------------------------------------


def test_owner_can_cancel_and_seats_come_back(client, admin_headers, user_headers):
    event_id = create_event(client, admin_headers)
    booking_id = book(client, user_headers, event_id, 4).json()["id"]
    assert seats_left(client, user_headers, event_id) == 6

    response = cancel(client, user_headers, booking_id)

    assert response.status_code == 200
    assert response.json()["status"] == "cancelled"
    assert response.json()["can_cancel"] is False
    assert seats_left(client, user_headers, event_id) == 10


def test_cannot_cancel_twice(client, admin_headers, user_headers):
    event_id = create_event(client, admin_headers)
    booking_id = book(client, user_headers, event_id, 4).json()["id"]
    cancel(client, user_headers, booking_id)

    response = cancel(client, user_headers, booking_id)

    assert response.status_code == 409
    assert seats_left(client, user_headers, event_id) == 10  # not returned twice


def test_double_cancel_returns_seats_only_once_even_with_a_stale_read(
    client, session_factory, admin_headers, user_headers
):
    from app.models import Booking

    event_id = create_event(client, admin_headers)
    booking_id = book(client, user_headers, event_id, 4).json()["id"]
    with session_factory() as slow, session_factory() as fast:
        user_id = fast.scalar(select(User.id).where(User.email == "user@example.com"))
        slow.get(Booking, booking_id)  # `slow` still believes it is confirmed

        services.cancel_booking(fast, user_id, booking_id)

        with pytest.raises(services.AlreadyCancelled):
            services.cancel_booking(slow, user_id, booking_id)

    assert seats_left(client, user_headers, event_id) == 10


def test_only_the_owner_can_cancel(
    client, admin_headers, user_headers, other_user_headers
):
    event_id = create_event(client, admin_headers)
    booking_id = book(client, user_headers, event_id, 2).json()["id"]

    response = cancel(client, other_user_headers, booking_id)

    assert response.status_code == 403
    assert my_bookings(client, user_headers)[0]["status"] == "confirmed"
    assert seats_left(client, user_headers, event_id) == 8


def test_cancel_unknown_booking_returns_404(client, user_headers):
    assert cancel(client, user_headers, 999).status_code == 404


def test_cancel_requires_login(client):
    assert client.post("/api/bookings/1/cancel").status_code == 401


def test_cannot_cancel_after_the_event_has_started(
    client, admin_headers, user_headers
):
    event_id = create_event(client, admin_headers)
    booking_id = book(client, user_headers, event_id, 2).json()["id"]
    # The admin reschedules the event into the past.
    client.put(
        f"/api/events/{event_id}",
        json={**EVENT, "starts_at": "2020-01-01T10:00:00Z"},
        headers=admin_headers,
    )

    response = cancel(client, user_headers, booking_id)

    assert response.status_code == 409
    booking = my_bookings(client, user_headers)[0]
    assert booking["status"] == "confirmed"
    assert booking["can_cancel"] is False


# ---- deleting events that have bookings ------------------------------------------


def test_cannot_delete_an_event_that_has_bookings(client, admin_headers, user_headers):
    event_id = create_event(client, admin_headers)
    book(client, user_headers, event_id)

    response = client.delete(f"/api/events/{event_id}", headers=admin_headers)

    assert response.status_code == 409
    assert len(client.get("/api/events", headers=admin_headers).json()) == 1
