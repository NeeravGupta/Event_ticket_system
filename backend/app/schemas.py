"""Shapes of request and response data."""
from datetime import datetime, timezone

from pydantic import (
    AwareDatetime,
    BaseModel,
    ConfigDict,
    EmailStr,
    field_validator,
)


class UserRegister(BaseModel):
    email: EmailStr
    password: str


class UserOut(BaseModel):
    """What the API returns. The password hash is deliberately left out."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    email: EmailStr
    role: str


class UserLogin(UserRegister):
    """Login takes the same fields as registration."""


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class EventCreate(BaseModel):
    event_code: str
    name: str
    venue: str
    category: str
    starts_at: AwareDatetime  # the time zone is required
    ticket_price: int
    seats_available: int

    @field_validator("starts_at")
    @classmethod
    def to_utc(cls, value: datetime) -> datetime:
        return value.astimezone(timezone.utc).replace(tzinfo=None)


class EventOut(EventCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    starts_at: datetime

    @field_validator("starts_at")
    @classmethod
    def to_utc(cls, value: datetime) -> datetime:
        return value.replace(tzinfo=timezone.utc)  # SQLite drops the zone
