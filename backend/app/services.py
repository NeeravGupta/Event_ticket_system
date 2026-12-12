"""Business rules, kept separate from HTTP handling."""
from datetime import date, datetime, time, timedelta, timezone

from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.auth import hash_password, verify_password
from app.models import Event, User
from app.schemas import EventCreate


class EmailAlreadyRegistered(Exception):
    pass


class InvalidCredentials(Exception):
    pass


class DuplicateEventCode(Exception):
    pass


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


def create_event(db: Session, data: EventCreate) -> Event:
    event = Event(**data.model_dump())
    db.add(event)
    try:
        db.commit()
    except IntegrityError:  # event_code is unique
        db.rollback()
        raise DuplicateEventCode
    return event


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
