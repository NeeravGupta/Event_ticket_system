from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.database import Base, engine
from app.routes import router


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(engine)  # create any missing tables
    yield


app = FastAPI(title="Event Ticket Booking System", lifespan=lifespan)
app.include_router(router)
