from typing import Annotated
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator, model_validator


class AuthorCreate(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    email: EmailStr
    biography: str | None = Field(default=None, max_length=4000)

    @field_validator("name")
    @classmethod
    def normalize_name(cls, value: str) -> str:
        normalized = " ".join(value.split())
        if len(normalized) < 2:
            raise ValueError("Имя автора должно содержать не менее двух символов")
        return normalized


class AuthorUpdate(BaseModel):
    name: Annotated[str, Field(min_length=2, max_length=120)] | None = None
    email: EmailStr | None = None
    biography: str | None = Field(default=None, max_length=4000)

    @field_validator("name")
    @classmethod
    def normalize_name(cls, value: str | None) -> str | None:
        return " ".join(value.split()) if value is not None else None

    @model_validator(mode="after")
    def require_changes(self) -> "AuthorUpdate":
        if not self.model_fields_set:
            raise ValueError("Передайте поле для обновления")
        if any(
            field in self.model_fields_set and getattr(self, field) is None
            for field in ("name", "email")
        ):
            raise ValueError("Имя и email не могут быть null")
        return self


class AuthorRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    email: EmailStr
    biography: str | None
