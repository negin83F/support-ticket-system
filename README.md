# Support Ticket Management System

A beginner-friendly REST API project for managing support tickets.

## Current state

The FastAPI application has one endpoint: `GET /health`, which returns `{"status":"ok"}`. Ticket storage and ticket endpoints are planned but not implemented yet. See [project plan](docs/PROJECT_PLAN.md) for the roadmap.

## Planned technology stack

- Python and FastAPI for the API
- SQLite for the first local database
- SQLAlchemy for database access
- Pydantic for request and response validation
- Pytest for tests
- PostgreSQL and Alembic for a later database milestone

## Run the current API

```sh
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Visit `http://127.0.0.1:8000/health` to check the API. FastAPI's interactive API documentation is at `http://127.0.0.1:8000/docs`.
