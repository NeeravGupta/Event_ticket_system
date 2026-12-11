"""HTTP endpoints."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app import services
from app.auth import create_access_token
from app.database import get_db
from app.schemas import Token, UserLogin, UserOut, UserRegister

router = APIRouter(prefix="/api")


@router.post("/auth/register", response_model=UserOut, status_code=201)
def register(data: UserRegister, db: Session = Depends(get_db)):
    try:
        return services.register_user(db, data.email, data.password)
    except services.EmailAlreadyRegistered:
        raise HTTPException(status_code=409, detail="Email already registered")


@router.post("/auth/login", response_model=Token)
def login(data: UserLogin, db: Session = Depends(get_db)):
    try:
        user = services.authenticate(db, data.email, data.password)
    except services.InvalidCredentials:
        raise HTTPException(status_code=401, detail="Invalid email or password")
    return Token(access_token=create_access_token(user.id))
