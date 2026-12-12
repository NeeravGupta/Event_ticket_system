"""Shapes of request and response data."""
from datetime import datetime, timezone
from typing import Annotated

from pydantic import (
    AfterValidator,
    AwareDatetime,
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
    StringConstraints,
    field_validator,
)

from app.auth import MAX_PASSWORD_BYTES


def _fits_bcrypt(password: str) -> str:
    if len(password.encode()) > MAX_PASSWORD_BYTES:
        raise ValueError(f"Password must be at most {MAX_PASSWORD_BYTES} bytes")
    return password


class UserRegister(BaseModel):
    email: EmailStr
    password: Annotated[str, Field(min_length=8), AfterValidator(_fits_bcrypt)]


class UserOut(BaseModel):
    """What the API returns. The password hash is deliberately left out."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    email: EmailStr
    role: str


class UserLogin(BaseModel):
    """Login accepts any password: a wrong one is a 401, not a format error."""

    email: EmailStr
    password: str


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


# Text that must contain something once surrounding spaces are removed.
NonBlank = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]


class EventBase(BaseModel):
    """Details an admin can edit. Seats are deliberately not included."""

    event_code: NonBlank
    name: NonBlank
    venue: NonBlank
    category: NonBlank
    starts_at: AwareDatetime  # the time zone is required
    ticket_price: int = Field(ge=0)

    @field_validator("starts_at")
    @classmethod
    def to_utc(cls, value: datetime) -> datetime:
        return value.astimezone(timezone.utc).replace(tzinfo=None)


class EventCreate(EventBase):
    seats_available: int = Field(ge=0)


class EventUpdate(EventBase):
    """Any seats_available sent with an update is ignored."""


class EventOut(EventCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    starts_at: datetime

    @field_validator("starts_at")
    @classmethod
    def to_utc(cls, value: datetime) -> datetime:
        return value.replace(tzinfo=timezone.utc)  # SQLite drops the zone


# A whole number of at least 1. strict=True rejects 1.5, "2" and true.
PositiveWholeNumber = Annotated[int, Field(strict=True, ge=1)]


class BookingCreate(BaseModel):
    tickets: PositiveWholeNumber


class AddSeats(BaseModel):
    seats: PositiveWholeNumber


class BookingOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    event_id: int
    tickets: int
    total_price: int
    status: str
    booked_at: datetime
    event_name: str
    event_starts_at: datetime
    can_cancel: bool

    @field_validator("booked_at", "event_starts_at")
    @classmethod
    def mark_as_utc(cls, value: datetime) -> datetime:
        return value.replace(tzinfo=timezone.utc)
