from datetime import UTC, datetime
from typing import Annotated, Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

ISBN13 = Annotated[str, Field(pattern=r"^\d{13}$")]
SortOrder = Literal["title", "-title", "publication_year", "-publication_year"]


class BookCreate(BaseModel):
    title: str = Field(min_length=3, max_length=160)
    author_id: UUID
    genre_ids: list[int] = Field(min_length=1, max_length=5)
    isbn: ISBN13
    publication_year: int = Field(ge=1450, le=2100)
    total_copies: int = Field(default=1, ge=1, le=1000)

    @field_validator("title")
    @classmethod
    def normalize_title(cls, value: str) -> str:
        title = " ".join(value.split())
        if len(title) < 3:
            raise ValueError("Название должно содержать не менее трёх символов")
        return title

    @field_validator("genre_ids")
    @classmethod
    def unique_genres(cls, value: list[int]) -> list[int]:
        if len(value) != len(set(value)):
            raise ValueError("Жанры не должны повторяться")
        return value

    @model_validator(mode="after")
    def validate_year(self) -> "BookCreate":
        if self.publication_year > datetime.now(UTC).year:
            raise ValueError("Год публикации не может быть в будущем")
        return self


class BookUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=3, max_length=160)
    author_id: UUID | None = None
    genre_ids: list[int] | None = Field(default=None, min_length=1, max_length=5)
    isbn: ISBN13 | None = None
    publication_year: int | None = Field(default=None, ge=1450, le=2100)
    total_copies: int | None = Field(default=None, ge=1, le=1000)

    @model_validator(mode="after")
    def validate_update(self) -> "BookUpdate":
        if not self.model_fields_set:
            raise ValueError("Передайте поле для обновления")
        if any(getattr(self, name) is None for name in self.model_fields_set):
            raise ValueError("Переданные поля не могут быть null")
        if "title" in self.model_fields_set:
            self.title = " ".join(self.title.split())
        if "genre_ids" in self.model_fields_set and len(self.genre_ids) != len(set(self.genre_ids)):
            raise ValueError("Жанры не должны повторяться")
        if self.publication_year and self.publication_year > datetime.now(UTC).year:
            raise ValueError("Год публикации не может быть в будущем")
        return self


class BookRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    title: str
    author_id: UUID
    genres: list[str]
    isbn: str
    publication_year: int
    available: bool
    total_copies: int
