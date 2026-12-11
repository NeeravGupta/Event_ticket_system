"""Database connection and session handling."""
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

engine = create_engine(
    "sqlite:///./tickets.db", connect_args={"check_same_thread": False}
)
SessionLocal = sessionmaker(bind=engine)


class Base(DeclarativeBase):
    """Parent class for all database models."""


def get_db():
    """Give each request its own session and close it afterwards."""
    with SessionLocal() as db:
        yield db
