from uuid import UUID

from pydantic import BaseModel, EmailStr, Field, field_validator


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=12, max_length=128)
    display_name: str = Field(min_length=2, max_length=120)

    @field_validator("password")
    @classmethod
    def enforce_password_policy(cls, password: str) -> str:
        if len(password.encode("utf-8")) > 72:
            raise ValueError("Пароль должен занимать не более 72 байт")
        checks = (
            any(char.islower() for char in password),
            any(char.isupper() for char in password),
            any(char.isdigit() for char in password),
            any(not char.isalnum() for char in password),
        )
        if not all(checks):
            raise ValueError("Пароль должен включать строчную, заглавную букву, цифру и символ")
        return password

    @field_validator("display_name")
    @classmethod
    def normalize_display_name(cls, value: str) -> str:
        return " ".join(value.split())


class TokenPair(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int = 1200


class RefreshRequest(BaseModel):
    refresh_token: str


class UserRead(BaseModel):
    id: UUID
    email: str
    role: str
    display_name: str


class ProfileRead(BaseModel):
    id: int
    user_id: UUID
    display_name: str
    phone: str | None
