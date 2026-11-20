"""FastAPI application entry point."""

from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.database import Base, engine
from app.routes.health import router as health_router
from app.routes.tickets import router as tickets_router


@asynccontextmanager
async def lifespan(_app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(title="Support Ticket Management System", lifespan=lifespan)
app.include_router(health_router)
app.include_router(tickets_router)
