# Todo backend

FastAPI CRUD API for todos, stored in SQLite.

## Run

```sh
uv sync
uv run alembic upgrade head
uv run uvicorn app.main:app --reload
```

API docs: http://localhost:8000/docs

Data is stored in `todo.db`.

## Test and lint

```sh
uv run pytest
uv run ruff check --fix
uv run ruff format
```

Tests use temporary databases, never `todo.db`.

## Settings

Set these as environment variables:

| Variable | Default | Purpose |
|---|---|---|
| `DATABASE_URL` | `todo.db` in this folder | Database to use |
| `LOG_LEVEL` | `INFO` | Lowest log level shown |
| `CORS_ORIGINS` | `http://localhost:5173,http://127.0.0.1:5173` | Comma-separated origins allowed to call the API from a browser |

## Structure

| Folder in `app/` | Role |
|---|---|
| `routes/` | HTTP endpoints; call services |
| `services/` | Logic and commits; call repositories |
| `repositories/` | Database queries |
| `middleware/` | Request logging and error handling |

## Change the schema

Edit `app/models.py`, then:

```sh
uv run alembic revision --autogenerate -m "describe the change"
uv run alembic upgrade head
```
