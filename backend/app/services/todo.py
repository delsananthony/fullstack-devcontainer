import logging
from collections.abc import Sequence

from sqlalchemy.orm import Session

from app.exceptions import TodoNotFoundError
from app.models import Todo
from app.repositories.todo import TodoRepository
from app.schemas import TodoCreate, TodoUpdate

logger = logging.getLogger(__name__)


class TodoService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.todos = TodoRepository(db)

    def list_todos(self) -> Sequence[Todo]:
        return self.todos.list_visible()

    def get(self, id: int) -> Todo:
        todo = self.todos.get_visible(id)
        if todo is None:
            raise TodoNotFoundError
        return todo

    def create(self, payload: TodoCreate) -> Todo:
        todo = Todo(**payload.model_dump())
        self.todos.add(todo)
        self.db.commit()
        logger.info("Created todo %s", todo.id)
        return todo

    def update(self, id: int, payload: TodoUpdate) -> Todo:
        # only change the fields that were sent
        todo = self.get(id)
        for field, value in payload.model_dump(exclude_unset=True).items():
            setattr(todo, field, value)
        self.db.commit()
        logger.info("Updated todo %s", todo.id)
        return todo

    def soft_delete(self, id: int) -> Todo:
        # set hide to true, the row stays in the database
        todo = self.get(id)
        todo.hide = True
        self.db.commit()
        logger.info("Deleted todo %s", todo.id)
        return todo
