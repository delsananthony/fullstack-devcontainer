import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models import Todo

NOT_FOUND = {"detail": "Todo not found"}


def add_todo(db: Session, title: str = "Buy milk", **fields) -> int:
    todo = Todo(title=title, **fields)
    db.add(todo)
    db.commit()
    return todo.id


# Create


def test_create_uses_defaults(client: TestClient):
    response = client.post("/todo", json={"title": "Buy milk"})

    assert response.status_code == 201
    todo = response.json()
    assert todo == {
        "id": todo["id"],
        "title": "Buy milk",
        "description": None,
        "done": False,
        "hide": False,
    }
    assert client.get(f"/todo/{todo['id']}").json() == todo


def test_create_with_all_fields(client: TestClient, db: Session):
    fields = {
        "title": "Buy milk",
        "description": "Two litres",
        "done": True,
        "hide": True,
    }

    response = client.post("/todo", json=fields)

    assert response.status_code == 201
    created = response.json()
    assert created == {"id": created["id"], **fields}
    todo = db.get_one(Todo, created["id"])
    assert {name: getattr(todo, name) for name in fields} == fields


def test_create_accepts_longest_title(client: TestClient):
    response = client.post("/todo", json={"title": "x" * 255})

    assert response.status_code == 201


@pytest.mark.parametrize(
    "payload",
    [{}, {"title": None}, {"title": ""}, {"title": "x" * 256}],
    ids=["missing", "null", "empty", "too long"],
)
def test_create_rejects_invalid_title(client: TestClient, payload: dict):
    response = client.post("/todo", json=payload)

    assert response.status_code == 422
    assert client.get("/todo").json() == []


# List


def test_list_is_empty_without_todos(client: TestClient):
    response = client.get("/todo")

    assert response.status_code == 200
    assert response.json() == []


def test_list_is_ordered_by_id_without_hidden_todos(client: TestClient, db: Session):
    # Inserted out of order, so the order can't come from insertion.
    add_todo(db, "third", id=3)
    add_todo(db, "first", id=1)
    add_todo(db, "hidden", id=2, hide=True)

    response = client.get("/todo")

    assert [todo["title"] for todo in response.json()] == ["first", "third"]


# Get


def test_get(client: TestClient, db: Session):
    id = add_todo(db, description="Two litres")

    response = client.get(f"/todo/{id}")

    assert response.status_code == 200
    assert response.json() == {
        "id": id,
        "title": "Buy milk",
        "description": "Two litres",
        "done": False,
        "hide": False,
    }


def test_get_rejects_non_integer_id(client: TestClient):
    assert client.get("/todo/abc").status_code == 422


@pytest.mark.xfail(
    strict=True, reason="Known bug: ids too large for SQLite return a 500"
)
def test_get_with_id_too_large_for_sqlite(client: TestClient):
    assert client.get(f"/todo/{2**63}").status_code in (404, 422)


# Update


@pytest.mark.parametrize(
    "changes",
    [
        {"title": "Buy bread"},
        {"description": "Three litres"},
        {"description": None},
        {"done": True},
        {"title": "Buy bread", "done": True},
        {},
    ],
)
def test_update_only_changes_sent_fields(
    client: TestClient, db: Session, changes: dict
):
    id = add_todo(db, description="Two litres")
    before = client.get(f"/todo/{id}").json()

    response = client.patch(f"/todo/{id}", json=changes)

    assert response.status_code == 200
    assert response.json() == before | changes
    assert client.get(f"/todo/{id}").json() == before | changes


@pytest.mark.parametrize(
    "changes",
    [{"title": None}, {"done": None}, {"title": ""}, {"title": "x" * 256}],
    ids=["null title", "null done", "empty title", "long title"],
)
def test_update_rejects_invalid_values(client: TestClient, db: Session, changes: dict):
    id = add_todo(db)
    before = client.get(f"/todo/{id}").json()

    response = client.patch(f"/todo/{id}", json=changes)

    assert response.status_code == 422
    assert client.get(f"/todo/{id}").json() == before


def test_update_ignores_hide(client: TestClient, db: Session):
    id = add_todo(db)

    response = client.patch(f"/todo/{id}", json={"hide": True})

    assert response.status_code == 200
    assert response.json()["hide"] is False
    assert client.get(f"/todo/{id}").status_code == 200


# Delete


def test_delete_hides_todo_but_keeps_row(client: TestClient, db: Session):
    id = add_todo(db)
    other_id = add_todo(db, "Buy bread")

    response = client.patch(f"/todo/{id}/delete")

    assert response.status_code == 200
    assert response.json()["hide"] is True
    assert [todo["id"] for todo in client.get("/todo").json()] == [other_id]
    db.expire_all()
    assert db.get_one(Todo, id).hide is True


# Missing and hidden todos


@pytest.mark.parametrize("hidden", [False, True], ids=["missing", "hidden"])
@pytest.mark.parametrize(
    ("method", "path", "payload"),
    [
        ("GET", "/todo/1", None),
        ("PATCH", "/todo/1", {"title": "Changed"}),
        ("PATCH", "/todo/1/delete", None),
    ],
    ids=["get", "update", "delete"],
)
def test_missing_or_hidden_todo_is_not_found(
    client: TestClient,
    db: Session,
    method: str,
    path: str,
    payload: dict | None,
    hidden: bool,
):
    if hidden:
        add_todo(db, id=1, hide=True)

    response = client.request(method, path, json=payload)

    assert response.status_code == 404
    assert response.json() == NOT_FOUND
    if hidden:
        db.expire_all()
        assert db.get_one(Todo, 1).title == "Buy milk"
