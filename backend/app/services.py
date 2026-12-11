"""Business rules, kept separate from HTTP handling."""
from sqlalchemy import select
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
