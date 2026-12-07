from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status

from app.core.dependencies import get_pagination, get_store
from app.repositories.memory import Author, MemoryStore
from app.schemas.authors import AuthorCreate, AuthorRead, AuthorUpdate
from app.schemas.books import BookRead
from app.schemas.pagination import Page, PaginationParams

router = APIRouter(prefix="/authors", tags=["authors"])
Store = Annotated[MemoryStore, Depends(get_store)]
Pagination = Annotated[PaginationParams, Depends(get_pagination)]


@router.get("", response_model=Page[AuthorRead], summary="List authors")
def list_authors(
    store: Store,
    pagination: Pagination,
    q: str | None = Query(default=None, max_length=120),
) -> Page[AuthorRead]:
    records = list(store.authors.values())
    if q:
        needle = q.casefold()
        records = [author for author in records if needle in author.name.casefold()]
    records.sort(key=lambda author: author.name.casefold())
    start = (pagination.page - 1) * pagination.size
    return Page[AuthorRead](
        items=records[start : start + pagination.size],
        total=len(records),
        page=pagination.page,
        size=pagination.size,
    )


@router.get("/{author_id}", response_model=AuthorRead, responses={404: {"description": "Author not found"}})
def get_author(author_id: UUID, store: Store) -> Author:
    author = store.authors.get(author_id)
    if author is None:
        raise HTTPException(status_code=404, detail="Author not found")
    return author


@router.post("", response_model=AuthorRead, status_code=status.HTTP_201_CREATED, responses={409: {"description": "Email already exists"}})
def create_author(payload: AuthorCreate, store: Store) -> Author:
    email = str(payload.email).casefold()
    if any(author.email.casefold() == email for author in store.authors.values()):
        raise HTTPException(status_code=409, detail="An author with this email already exists")
    return store.create_author(payload)


@router.patch("/{author_id}", response_model=AuthorRead, responses={404: {"description": "Author not found"}, 409: {"description": "Email already exists"}})
def update_author(author_id: UUID, payload: AuthorUpdate, store: Store) -> Author:
    author = store.authors.get(author_id)
    if author is None:
        raise HTTPException(status_code=404, detail="Author not found")
    values = payload.model_dump(exclude_unset=True)
    if "email" in values:
        email = str(values["email"]).casefold()
        if any(other.id != author_id and other.email.casefold() == email for other in store.authors.values()):
            raise HTTPException(status_code=409, detail="An author with this email already exists")
    return store.update_author(author, payload)


@router.delete("/{author_id}", status_code=status.HTTP_204_NO_CONTENT, responses={404: {"description": "Author not found"}, 409: {"description": "Author has books"}})
def delete_author(author_id: UUID, store: Store) -> Response:
    if author_id not in store.authors:
        raise HTTPException(status_code=404, detail="Author not found")
    if any(book.author_id == author_id for book in store.books.values()):
        raise HTTPException(status_code=409, detail="Remove the author's books first")
    del store.authors[author_id]
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/{author_id}/books", response_model=Page[BookRead], summary="List books by author", responses={404: {"description": "Author not found"}})
def list_author_books(author_id: UUID, store: Store, pagination: Pagination) -> Page[BookRead]:
    if author_id not in store.authors:
        raise HTTPException(status_code=404, detail="Author not found")
    records = sorted(
        (book for book in store.books.values() if book.author_id == author_id),
        key=lambda book: book.title.casefold(),
    )
    start = (pagination.page - 1) * pagination.size
    return Page[BookRead](
        items=records[start : start + pagination.size],
        total=len(records),
        page=pagination.page,
        size=pagination.size,
    )
