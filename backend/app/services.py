"""Business rules, kept separate from HTTP handling."""
from datetime import date, datetime, time, timedelta, timezone

from sqlalchemy import func, select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.auth import hash_password, verify_password
from app.models import Booking, Event, User
from app.schemas import EventCreate, EventUpdate


class EmailAlreadyRegistered(Exception):
    pass


class InvalidCredentials(Exception):
    pass


class DuplicateEventCode(Exception):
    pass


class EventNotFound(Exception):
    pass


class EventStarted(Exception):
    pass


class EventHasBookings(Exception):
    pass


class BookingNotFound(Exception):
    pass


class NotYourBooking(Exception):
    pass


class AlreadyCancelled(Exception):
    pass


class NotEnoughSeats(Exception):
    def __init__(self, available: int):
        self.available = available


def register_user(db: Session, email: str, password: str) -> User:
    user = User(email=email, password_hash=hash_password(password))
    db.add(user)
    try:
        db.commit()
    except IntegrityError:  # the unique email rule in the database
        db.rollback()
        raise EmailAlreadyRegistered
    return user


def authenticate(db: Session, email: str, password: str) -> User:
    user = db.scalar(select(User).where(User.email == email))
    if user is None or not verify_password(password, user.password_hash):
        raise InvalidCredentials
    return user


def _save_event(db: Session) -> None:
    """Commit, turning a clash on the unique event code into a clear error."""
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise DuplicateEventCode


def create_event(db: Session, data: EventCreate) -> Event:
    event = Event(**data.model_dump())
    db.add(event)
    _save_event(db)
    return event


def update_event(db: Session, event_id: int, data: EventUpdate) -> Event:
    event = db.get(Event, event_id)
    if event is None:
        raise EventNotFound
    for field, value in data.model_dump().items():
        setattr(event, field, value)
    _save_event(db)
    return event


def delete_event(db: Session, event_id: int) -> None:
    event = db.get(Event, event_id)
    if event is None:
        raise EventNotFound
    has_bookings = db.scalar(
        select(func.count()).select_from(Booking).where(Booking.event_id == event_id)
    )
    if has_bookings:  # keep the booking history intact
        raise EventHasBookings
    db.delete(event)
    db.commit()


def search_events(
    db: Session,
    name: str | None = None,
    venue: str | None = None,
    category: str | None = None,
    date_from: date | None = None,
    date_to: date | None = None,
    min_price: int | None = None,
    max_price: int | None = None,
) -> list[Event]:
    """Upcoming events that match every filter given, soonest first."""
    now = datetime.now(timezone.utc).replace(tzinfo=None)  # stored as naive UTC
    query = select(Event).where(Event.starts_at > now)

    if name:
        query = query.where(Event.name.icontains(name, autoescape=True))
    if venue:
        query = query.where(Event.venue.icontains(venue, autoescape=True))
    if category:
        query = query.where(func.lower(Event.category) == category.lower())
    if date_from:
        query = query.where(Event.starts_at >= datetime.combine(date_from, time.min))
    if date_to:  # include the whole end day
        day_after = datetime.combine(date_to + timedelta(days=1), time.min)
        query = query.where(Event.starts_at < day_after)
    if min_price is not None:
        query = query.where(Event.ticket_price >= min_price)
    if max_price is not None:
        query = query.where(Event.ticket_price <= max_price)

    return list(db.scalars(query.order_by(Event.starts_at)))


def _fresh_event(db: Session, event_id: int) -> Event | None:
    """Load an event straight from the database, ignoring anything remembered."""
    query = select(Event).where(Event.id == event_id)
    return db.scalar(query.execution_options(populate_existing=True))


def book_tickets(db: Session, user_id: int, event_id: int, tickets: int) -> Booking:
    now = datetime.now(timezone.utc).replace(tzinfo=None)

    # One atomic statement checks the rules AND takes the seats. If two buyers
    # race, the database handles them one at a time, so seats never go negative.
    taken = db.execute(
        update(Event)
        .where(
            Event.id == event_id,
            Event.starts_at > now,
            Event.seats_available >= tickets,
        )
        .values(seats_available=Event.seats_available - tickets)
        .execution_options(synchronize_session=False)
    )
    event = _fresh_event(db, event_id)

    if taken.rowcount == 0:  # nothing was booked: work out why
        db.rollback()
        if event is None:
            raise EventNotFound
        if event.starts_at <= now:
            raise EventStarted
        raise NotEnoughSeats(event.seats_available)

    booking = Booking(
        user_id=user_id,
        event_id=event_id,
        tickets=tickets,
        total_price=event.ticket_price * tickets,
        booked_at=now,
        status="confirmed",
    )
    db.add(booking)
    db.commit()
    return booking


def add_seats(db: Session, event_id: int, seats: int) -> Event:
    added = db.execute(
        update(Event)
        .where(Event.id == event_id)
        .values(seats_available=Event.seats_available + seats)
        .execution_options(synchronize_session=False)
    )
    if added.rowcount == 0:
        raise EventNotFound
    db.commit()
    return _fresh_event(db, event_id)


def list_user_bookings(db: Session, user_id: int) -> list[Booking]:
    query = (
        select(Booking)
        .where(Booking.user_id == user_id)
        .order_by(Booking.booked_at.desc(), Booking.id.desc())
    )
    return list(db.scalars(query))


def cancel_booking(db: Session, user_id: int, booking_id: int) -> Booking:
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    booking = db.scalar(
        select(Booking)
        .where(Booking.id == booking_id)
        .execution_options(populate_existing=True)
    )
    if booking is None:
        raise BookingNotFound
    if booking.user_id != user_id:
        raise NotYourBooking
    if booking.status == "cancelled":
        raise AlreadyCancelled
    if booking.event.starts_at <= now:
        raise EventStarted

    # Only a still-confirmed booking can be switched to cancelled. If two
    # cancel requests race, one of them changes zero rows and is refused, so
    # the seats can only be returned once.
    switched = db.execute(
        update(Booking)
        .where(Booking.id == booking_id, Booking.status == "confirmed")
        .values(status="cancelled")
        .execution_options(synchronize_session=False)
    )
    if switched.rowcount == 0:
        db.rollback()
        raise AlreadyCancelled
    db.execute(
        update(Event)
        .where(Event.id == booking.event_id)
        .values(seats_available=Event.seats_available + booking.tickets)
        .execution_options(synchronize_session=False)
    )
    db.commit()
    db.refresh(booking)
    return booking


def create_admin(db: Session, email: str, password: str) -> User:
    """Make an admin. Admins cannot be created through the public API.

    If the email is already registered, that user is promoted and keeps
    their existing password.
    """
    user = db.scalar(select(User).where(User.email == email))
    if user is None:
        user = User(email=email, password_hash=hash_password(password), role="admin")
        db.add(user)
    else:
        user.role = "admin"
    db.commit()
    return user
