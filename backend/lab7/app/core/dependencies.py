from fastapi import Query, Request

from app.repositories.memory import MemoryStore
from app.schemas.pagination import PaginationParams


def get_store(request: Request) -> MemoryStore:
    return request.app.state.store


def get_pagination(
    page: int = Query(default=1, ge=1),
    size: int = Query(default=20, ge=1, le=100),
) -> PaginationParams:
    return PaginationParams(page=page, size=size)
