from sqlalchemy import String, Text, false
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class Todo(Base):
    __tablename__ = "todos"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(255))
    description: Mapped[str | None] = mapped_column(Text)
    done: Mapped[bool] = mapped_column(default=False, server_default=false())
    # Soft-delete flag: hidden todos are treated as deleted by the API.
    hide: Mapped[bool] = mapped_column(default=False, server_default=false())
