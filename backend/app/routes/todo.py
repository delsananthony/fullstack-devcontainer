from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas import TodoCreate, TodoRead, TodoUpdate
from app.services.todo import TodoService

router = APIRouter(prefix="/todo", tags=["todo"])


def get_todo_service(db: Annotated[Session, Depends(get_db)]) -> TodoService:
    return TodoService(db)


Service = Annotated[TodoService, Depends(get_todo_service)]


@router.get("", response_model=list[TodoRead])
def todo_list(service: Service):
    return service.list_todos()


@router.get("/{id}", response_model=TodoRead)
def todo_get(id: int, service: Service):
    return service.get(id)


@router.post("", response_model=TodoRead, status_code=status.HTTP_201_CREATED)
def todo_create(payload: TodoCreate, service: Service):
    return service.create(payload)


@router.patch("/{id}", response_model=TodoRead)
def todo_update(id: int, payload: TodoUpdate, service: Service):
    return service.update(id, payload)


@router.patch("/{id}/delete", response_model=TodoRead)
def todo_delete(id: int, service: Service):
    return service.soft_delete(id)
