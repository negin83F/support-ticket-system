# Support Ticket Management API

FastAPI service for creating, viewing, updating, and deleting support tickets. Data is stored in SQLite through SQLAlchemy.

## Setup

Requires Python 3.11 or newer.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install --no-cache-dir -r requirements.txt
.venv/bin/python -m uvicorn app.main:app --reload
```

Server runs at `http://127.0.0.1:8000`. Open `/docs` for interactive API documentation. Tables are created when the app starts. By default, data is saved in `tickets.db` in the working directory; this file is ignored by Git. Set `DATABASE_URL` before starting the app to use another SQLite database, for example `DATABASE_URL=sqlite:///./local.db`.

## API

| Method | Path | Result |
| --- | --- | --- |
| `GET` | `/health` | `200` with `{"status":"ok"}` |
| `POST` | `/tickets` | `201` with created ticket |
| `GET` | `/tickets` | `200` with tickets ordered by ID |
| `GET` | `/tickets/{ticket_id}` | `200` with ticket |
| `PATCH` | `/tickets/{ticket_id}/status` | `200` with updated ticket |
| `DELETE` | `/tickets/{ticket_id}` | `204` with no body |

Create a ticket:

```sh
curl -i -X POST http://127.0.0.1:8000/tickets \
  -H 'Content-Type: application/json' \
  -d '{"title":"Cannot sign in","description":"Login returns an error","priority":"high"}'
```

`title` and `description` are required, nonblank strings. `title` has a 200 character limit. `priority` accepts `low`, `medium`, or `high` and defaults to `medium`. New tickets start with status `open`. Responses include `id`, `title`, `description`, `status`, `priority`, `created_at`, and `updated_at`.

List and retrieve tickets:

```sh
curl http://127.0.0.1:8000/tickets
curl http://127.0.0.1:8000/tickets/1
```

Change status or delete a ticket:

```sh
curl -i -X PATCH http://127.0.0.1:8000/tickets/1/status \
  -H 'Content-Type: application/json' \
  -d '{"status":"in_progress"}'
curl -i -X DELETE http://127.0.0.1:8000/tickets/1
```

Status accepts `open`, `in_progress`, or `closed`. Missing tickets return `404`. Invalid request bodies and invalid ticket IDs return `422`.

## Tests

```sh
.venv/bin/python -m pip install --no-cache-dir -r requirements-dev.txt
.venv/bin/python -m pytest -q
```

Tests use separate temporary SQLite databases and leave the local ticket database untouched.
