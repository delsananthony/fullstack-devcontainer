from collections.abc import Sequence

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Todo


class TodoRepository:
    """Todo queries. Committing is left to the service."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def list_visible(self) -> Sequence[Todo]:
        return self.db.scalars(
            select(Todo).where(Todo.hide.is_(False)).order_by(Todo.id)
        ).all()

    def get_visible(self, id: int) -> Todo | None:
        return self.db.scalar(
            select(Todo).where(Todo.id == id, Todo.hide.is_(False))
        )

    def add(self, todo: Todo) -> None:
        self.db.add(todo)
