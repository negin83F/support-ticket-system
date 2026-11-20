"""FastAPI application entry point."""

from fastapi import FastAPI

from app.routes.health import router as health_router

app = FastAPI(title="Support Ticket Management System")
app.include_router(health_router)
