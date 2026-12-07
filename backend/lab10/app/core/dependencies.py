from typing import Annotated

from fastapi import Depends, Query, Request
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.pagination import PaginationParams

Database = Annotated[Session, Depends(get_db)]


def get_pagination(
    page: int = Query(default=1, ge=1),
    size: int = Query(default=20, ge=1, le=100),
) -> PaginationParams:
    return PaginationParams(page=page, size=size)


def get_request_id(request: Request) -> str:
    return request.state.request_id
