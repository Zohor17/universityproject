from datetime import UTC, datetime, timedelta
from typing import Literal

import jwt
from passlib.context import CryptContext

from app.config import settings

ALGORITHM = "HS256"
ACCESS_TTL = timedelta(minutes=20)
REFRESH_TTL = timedelta(days=7)
password_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    return password_context.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    return password_context.verify(password, password_hash)


def create_token(subject: str, role: str, token_type: Literal["access", "refresh"]) -> str:
    now = datetime.now(UTC)
    ttl = ACCESS_TTL if token_type == "access" else REFRESH_TTL
    return jwt.encode(
        {"sub": subject, "role": role, "exp": now + ttl, "iat": now, "type": token_type},
        settings.jwt_secret,
        algorithm=ALGORITHM,
    )


def create_token_pair(subject: str, role: str) -> dict[str, str | int]:
    return {
        "access_token": create_token(subject, role, "access"),
        "refresh_token": create_token(subject, role, "refresh"),
        "token_type": "bearer",
        "expires_in": int(ACCESS_TTL.total_seconds()),
    }


def decode_token(token: str, expected_type: Literal["access", "refresh"]) -> dict[str, object] | None:
    try:
        payload = jwt.decode(token, settings.jwt_secret, algorithms=[ALGORITHM])
    except jwt.InvalidTokenError:
        return None
    if payload.get("type") != expected_type:
        return None
    if not isinstance(payload.get("sub"), str) or not isinstance(payload.get("role"), str):
        return None
    return payload
