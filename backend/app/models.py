"""Database tables."""
from datetime import datetime, timezone

from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(unique=True)
    password_hash: Mapped[str]
    role: Mapped[str] = mapped_column(default="user")


class Event(Base):
    __tablename__ = "events"

    id: Mapped[int] = mapped_column(primary_key=True)
    event_code: Mapped[str] = mapped_column(unique=True)
    name: Mapped[str]
    venue: Mapped[str]
    category: Mapped[str]
    starts_at: Mapped[datetime]  # always stored in UTC
    ticket_price: Mapped[int]  # whole rupees, avoids float rounding
    seats_available: Mapped[int]


class Booking(Base):
    __tablename__ = "bookings"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    event_id: Mapped[int] = mapped_column(ForeignKey("events.id"))
    tickets: Mapped[int]
    total_price: Mapped[int]  # price at the time of booking x tickets
    booked_at: Mapped[datetime]  # UTC
    status: Mapped[str] = mapped_column(default="confirmed")  # or "cancelled"

    event: Mapped[Event] = relationship()

    @property
    def event_name(self) -> str:
        return self.event.name

    @property
    def event_starts_at(self) -> datetime:
        return self.event.starts_at

    @property
    def can_cancel(self) -> bool:
        """Only a confirmed booking for an event that has not started."""
        now = datetime.now(timezone.utc).replace(tzinfo=None)
        return self.status == "confirmed" and self.event.starts_at > now
