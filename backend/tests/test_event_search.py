import pytest

BASE = {
    "event_code": "CON-001",
    "name": "Winter Concert",
    "venue": "City Hall",
    "category": "concert",
    "starts_at": "2030-01-15T18:00:00Z",
    "ticket_price": 500,
    "seats_available": 100,
}

EVENTS = [
    BASE,
    {**BASE, "event_code": "CNF-001", "name": "Python Conference", "venue": "Tech Park",
     "category": "conference", "starts_at": "2030-03-10T09:00:00Z", "ticket_price": 1500},
    {**BASE, "event_code": "SPT-001", "name": "Cricket Final", "venue": "Stadium",
     "category": "sports", "starts_at": "2030-02-01T14:00:00Z", "ticket_price": 800},
    {**BASE, "event_code": "OLD-001", "name": "Old Show",
     "starts_at": "2020-01-01T10:00:00Z"},  # already in the past
]


@pytest.fixture(autouse=True)
def seeded_events(client, admin_headers):
    for event in EVENTS:
        client.post("/api/events", json=event, headers=admin_headers)


def codes(response):
    return [event["event_code"] for event in response.json()]


def test_list_shows_only_upcoming_events_soonest_first(client, user_headers):
    response = client.get("/api/events", headers=user_headers)

    assert response.status_code == 200
    assert codes(response) == ["CON-001", "SPT-001", "CNF-001"]


def test_list_requires_login(client):
    assert client.get("/api/events").status_code == 401


def test_search_requires_login(client):
    assert client.get("/api/events/search").status_code == 401


@pytest.mark.parametrize(
    "query, expected",
    [
        ({"name": "python"}, ["CNF-001"]),  # partial, any letter case
        ({"venue": "stadium"}, ["SPT-001"]),
        ({"category": "sports"}, ["SPT-001"]),
        ({"min_price": 600, "max_price": 1000}, ["SPT-001"]),
        ({"date_from": "2030-01-20", "date_to": "2030-02-28"}, ["SPT-001"]),
        ({"date_to": "2030-02-01"}, ["CON-001", "SPT-001"]),  # end date included
        ({"category": "concert", "max_price": 100}, []),  # filters combine
    ],
)
def test_search_filters(client, user_headers, query, expected):
    response = client.get("/api/events/search", params=query, headers=user_headers)

    assert response.status_code == 200
    assert codes(response) == expected
