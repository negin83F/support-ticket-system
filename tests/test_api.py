"""API tests with a separate SQLite database for each test."""

from datetime import datetime
from importlib import import_module

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import get_db

main_module = import_module("app.main")


@pytest.fixture
def client(tmp_path, monkeypatch):
    engine = create_engine(
        f"sqlite:///{tmp_path / 'test.db'}", connect_args={"check_same_thread": False}
    )
    sessions = sessionmaker(bind=engine, autoflush=False)
    monkeypatch.setattr(main_module, "engine", engine)

    def override_get_db():
        with sessions() as session:
            yield session

    main_module.app.dependency_overrides[get_db] = override_get_db
    try:
        with TestClient(main_module.app) as test_client:
            yield test_client
    finally:
        main_module.app.dependency_overrides.clear()
        engine.dispose()


def create_ticket(client, **changes):
    payload = {"title": "Login broken", "description": "Cannot sign in"} | changes
    return client.post("/tickets", json=payload)


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_create_ticket_defaults_and_timestamps(client):
    response = create_ticket(client)
    assert response.status_code == 201
    ticket = response.json()
    assert ticket["id"] == 1
    assert ticket["title"] == "Login broken"
    assert ticket["description"] == "Cannot sign in"
    assert ticket["status"] == "open"
    assert ticket["priority"] == "medium"
    assert datetime.fromisoformat(ticket["created_at"])
    assert datetime.fromisoformat(ticket["updated_at"])


def test_create_ticket_with_priority_and_trimmed_text(client):
    response = create_ticket(
        client, title="  Urgent  ", description="  Help now  ", priority="high"
    )
    assert response.status_code == 201
    assert response.json()["title"] == "Urgent"
    assert response.json()["description"] == "Help now"
    assert response.json()["priority"] == "high"


def test_list_tickets_empty_then_ordered(client):
    assert client.get("/tickets").json() == []
    first = create_ticket(client).json()
    second = create_ticket(client, title="Second").json()
    response = client.get("/tickets")
    assert response.status_code == 200
    assert [ticket["id"] for ticket in response.json()] == [first["id"], second["id"]]


def test_retrieve_ticket(client):
    created = create_ticket(client).json()
    response = client.get(f"/tickets/{created['id']}")
    assert response.status_code == 200
    assert response.json() == created


def test_update_status_and_timestamp(client):
    created = create_ticket(client).json()
    response = client.patch(f"/tickets/{created['id']}/status", json={"status": "in_progress"})
    assert response.status_code == 200
    assert response.json()["status"] == "in_progress"
    assert datetime.fromisoformat(response.json()["updated_at"]) >= datetime.fromisoformat(
        created["updated_at"]
    )
    assert client.get(f"/tickets/{created['id']}").json()["status"] == "in_progress"
    assert client.patch(f"/tickets/{created['id']}/status", json={"status": "closed"}).json()[
        "status"
    ] == "closed"


def test_delete_ticket(client):
    created = create_ticket(client).json()
    response = client.delete(f"/tickets/{created['id']}")
    assert response.status_code == 204
    assert response.content == b""
    assert client.get("/tickets").json() == []
    assert client.get(f"/tickets/{created['id']}").status_code == 404


@pytest.mark.parametrize("method,path,json_body", [
    ("GET", "/tickets/999", None),
    ("PATCH", "/tickets/999/status", {"status": "closed"}),
    ("DELETE", "/tickets/999", None),
])
def test_missing_ticket_returns_404(client, method, path, json_body):
    response = client.request(method, path, json=json_body)
    assert response.status_code == 404
    assert response.json() == {"detail": "Ticket not found"}


@pytest.mark.parametrize("payload", [
    {"description": "No title"},
    {"title": "", "description": "Body"},
    {"title": "  ", "description": "Body"},
    {"title": "X" * 201, "description": "Body"},
    {"title": "Valid", "description": "  "},
    {"title": "Valid", "description": "Body", "priority": "urgent"},
    {"title": "Valid", "description": "Body", "status": "closed"},
])
def test_invalid_create_returns_422(client, payload):
    response = client.post("/tickets", json=payload)
    assert response.status_code == 422
    assert client.get("/tickets").json() == []


@pytest.mark.parametrize("payload", [
    {},
    {"status": "pending"},
    {"status": "closed", "priority": "high"},
])
def test_invalid_status_update_returns_422(client, payload):
    created = create_ticket(client).json()
    response = client.patch(f"/tickets/{created['id']}/status", json=payload)
    assert response.status_code == 422
    assert client.get(f"/tickets/{created['id']}").json()["status"] == "open"


@pytest.mark.parametrize("path", ["/tickets/0", "/tickets/not-an-id"])
def test_invalid_ticket_id_returns_422(client, path):
    assert client.get(path).status_code == 422
