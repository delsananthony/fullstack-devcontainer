from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, field_validator

Title = Annotated[str, Field(min_length=1, max_length=255)]


class TodoCreate(BaseModel):
    title: Title
    description: str | None = None
    done: bool = False
    hide: bool = False


class TodoUpdate(BaseModel):
    # Every field may be omitted; updates only use the fields that were sent.
    title: Title | None = None
    description: str | None = None
    done: bool | None = None

    # Doesn't run on defaults, so it only rejects a null that was sent.
    @field_validator("title", "done")
    @classmethod
    def reject_null(cls, value: str | bool | None) -> str | bool:
        if value is None:
            raise ValueError("must not be null")
        return value


class TodoRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    description: str | None
    done: bool
    hide: bool
