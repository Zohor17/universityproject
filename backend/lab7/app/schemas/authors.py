from typing import Annotated
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator, model_validator


class AuthorCreate(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    email: EmailStr
    biography: str | None = Field(default=None, max_length=2000)

    @field_validator("name")
    @classmethod
    def normalize_name(cls, value: str) -> str:
        name = " ".join(value.split())
        if len(name) < 2:
            raise ValueError("Имя автора должно содержать не менее 2 символов")
        return name


class AuthorUpdate(BaseModel):
    name: Annotated[str, Field(min_length=2, max_length=120)] | None = None
    email: EmailStr | None = None
    biography: str | None = Field(default=None, max_length=2000)

    @field_validator("name")
    @classmethod
    def normalize_name(cls, value: str | None) -> str | None:
        if value is None:
            return value
        return " ".join(value.split())

    @model_validator(mode="after")
    def validate_patch(self) -> "AuthorUpdate":
        if not self.model_fields_set:
            raise ValueError("Передайте поле для обновления")
        if "name" in self.model_fields_set and (self.name is None or len(self.name) < 2):
            raise ValueError("Имя автора должно содержать не менее 2 символов")
        if "email" in self.model_fields_set and self.email is None:
            raise ValueError("Email не может быть null")
        return self


class AuthorRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    email: EmailStr
    biography: str | None
