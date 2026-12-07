from datetime import UTC, datetime
from typing import Annotated, Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

Genre = Literal["fiction", "fantasy", "history", "science", "poetry"]
ISBN13 = Annotated[str, Field(pattern=r"^\d{13}$")]


class BookCreate(BaseModel):
    title: str = Field(min_length=3, max_length=160)
    author_id: UUID
    genre: Genre
    isbn: ISBN13
    publication_year: int = Field(ge=1450, le=2100)
    available: bool = True
    total_copies: int = Field(default=1, ge=1, le=1000)

    @field_validator("title")
    @classmethod
    def normalize_title(cls, value: str) -> str:
        title = " ".join(value.split())
        if len(title) < 3:
            raise ValueError("Название должно содержать не менее 3 символов")
        return title

    @model_validator(mode="after")
    def publication_year_is_not_future(self) -> "BookCreate":
        if self.publication_year > datetime.now(UTC).year:
            raise ValueError("Год публикации не может быть в будущем")
        return self


class BookUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=3, max_length=160)
    author_id: UUID | None = None
    genre: Genre | None = None
    isbn: ISBN13 | None = None
    publication_year: int | None = Field(default=None, ge=1450, le=2100)
    available: bool | None = None
    total_copies: int | None = Field(default=None, ge=1, le=1000)

    @model_validator(mode="after")
    def require_at_least_one_field(self) -> "BookUpdate":
        if not self.model_fields_set:
            raise ValueError("Передайте хотя бы одно поле для обновления")
        if any(getattr(self, field) is None for field in self.model_fields_set):
            raise ValueError("Переданные поля не могут быть null")
        if "title" in self.model_fields_set:
            self.title = " ".join(self.title.split())
        if self.publication_year and self.publication_year > datetime.now(UTC).year:
            raise ValueError("Год публикации не может быть в будущем")
        return self


class BookRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    title: str
    author_id: UUID
    genre: Genre
    isbn: str
    publication_year: int
    available: bool
    total_copies: int
