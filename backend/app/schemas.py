"""Shapes of request and response data."""
from pydantic import BaseModel, ConfigDict, EmailStr


class UserRegister(BaseModel):
    email: EmailStr
    password: str


class UserOut(BaseModel):
    """What the API returns. The password hash is deliberately left out."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    email: EmailStr
    role: str
