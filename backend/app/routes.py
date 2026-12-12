"""HTTP endpoints."""
from datetime import date

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app import services
from app.auth import create_access_token, get_current_user, require_admin
from app.database import get_db
from app.models import User
from app.schemas import (
    AddSeats,
    BookingCreate,
    BookingOut,
    EventCreate,
    EventOut,
    EventUpdate,
    Token,
    UserLogin,
    UserOut,
    UserRegister,
)

router = APIRouter(prefix="/api")


@router.post("/auth/register", response_model=UserOut, status_code=201)
def register(data: UserRegister, db: Session = Depends(get_db)):
    try:
        return services.register_user(db, data.email, data.password)
    except services.EmailAlreadyRegistered:
        raise HTTPException(status_code=409, detail="Email already registered")


@router.get("/auth/me", response_model=UserOut)
def me(user: User = Depends(get_current_user)):
    """Lets the frontend ask who is logged in and whether they are an admin."""
    return user


@router.post("/auth/login", response_model=Token)
def login(data: UserLogin, db: Session = Depends(get_db)):
    try:
        user = services.authenticate(db, data.email, data.password)
    except services.InvalidCredentials:
        raise HTTPException(status_code=401, detail="Invalid email or password")
    return Token(access_token=create_access_token(user.id))


@router.post(
    "/events",
    response_model=EventOut,
    status_code=201,
    dependencies=[Depends(require_admin)],
)
def create_event(data: EventCreate, db: Session = Depends(get_db)):
    try:
        return services.create_event(db, data)
    except services.DuplicateEventCode:
        raise HTTPException(status_code=409, detail="Event code already exists")


@router.get(
    "/events", response_model=list[EventOut], dependencies=[Depends(get_current_user)]
)
def list_events(db: Session = Depends(get_db)):
    return services.search_events(db)


# Declared before any "/events/{id}" route so "search" is not read as an id.
@router.get(
    "/events/search",
    response_model=list[EventOut],
    dependencies=[Depends(get_current_user)],
)
def search_events(
    name: str | None = None,
    venue: str | None = None,
    category: str | None = None,
    date_from: date | None = None,
    date_to: date | None = None,
    min_price: int | None = None,
    max_price: int | None = None,
    db: Session = Depends(get_db),
):
    return services.search_events(
        db, name, venue, category, date_from, date_to, min_price, max_price
    )


@router.put(
    "/events/{event_id}",
    response_model=EventOut,
    dependencies=[Depends(require_admin)],
)
def update_event(event_id: int, data: EventUpdate, db: Session = Depends(get_db)):
    try:
        return services.update_event(db, event_id, data)
    except services.EventNotFound:
        raise HTTPException(status_code=404, detail="Event not found")
    except services.DuplicateEventCode:
        raise HTTPException(status_code=409, detail="Event code already exists")


@router.delete(
    "/events/{event_id}",
    status_code=204,
    dependencies=[Depends(require_admin)],
)
def delete_event(event_id: int, db: Session = Depends(get_db)):
    try:
        services.delete_event(db, event_id)
    except services.EventNotFound:
        raise HTTPException(status_code=404, detail="Event not found")
    except services.EventHasBookings:
        raise HTTPException(
            status_code=409, detail="Event has bookings and cannot be deleted"
        )


@router.post("/events/{event_id}/book", response_model=BookingOut, status_code=201)
def book_event(
    event_id: int,
    data: BookingCreate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    try:
        return services.book_tickets(db, user.id, event_id, data.tickets)
    except services.EventNotFound:
        raise HTTPException(status_code=404, detail="Event not found")
    except services.EventStarted:
        raise HTTPException(status_code=409, detail="This event has already started")
    except services.NotEnoughSeats as error:
        detail = "Sold out" if error.available == 0 else (
            f"Only {error.available} seats available"
        )
        raise HTTPException(status_code=409, detail=detail)


@router.post(
    "/events/{event_id}/add-seats",
    response_model=EventOut,
    dependencies=[Depends(require_admin)],
)
def add_event_seats(event_id: int, data: AddSeats, db: Session = Depends(get_db)):
    try:
        return services.add_seats(db, event_id, data.seats)
    except services.EventNotFound:
        raise HTTPException(status_code=404, detail="Event not found")


@router.get("/bookings/me", response_model=list[BookingOut])
def my_bookings(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return services.list_user_bookings(db, user.id)


@router.post("/bookings/{booking_id}/cancel", response_model=BookingOut)
def cancel_booking(
    booking_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    try:
        return services.cancel_booking(db, user.id, booking_id)
    except services.BookingNotFound:
        raise HTTPException(status_code=404, detail="Booking not found")
    except services.NotYourBooking:
        raise HTTPException(status_code=403, detail="This is not your booking")
    except services.AlreadyCancelled:
        raise HTTPException(status_code=409, detail="Booking is already cancelled")
    except services.EventStarted:
        raise HTTPException(
            status_code=409,
            detail="The event has already started, so this booking cannot be cancelled",
        )
