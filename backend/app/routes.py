"""HTTP endpoints."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app import services
from app.database import get_db
from app.schemas import UserOut, UserRegister

router = APIRouter(prefix="/api")


@router.post("/auth/register", response_model=UserOut, status_code=201)
def register(data: UserRegister, db: Session = Depends(get_db)):
    try:
        return services.register_user(db, data.email, data.password)
    except services.EmailAlreadyRegistered:
        raise HTTPException(status_code=409, detail="Email already registered")
