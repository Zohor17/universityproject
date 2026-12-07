from typing import Annotated, Literal
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status

from app.core.dependencies import get_pagination, get_store
from app.repositories.memory import Book, MemoryStore
from app.schemas.books import BookCreate, BookRead, BookUpdate
from app.schemas.pagination import Page, PaginationParams

router = APIRouter(prefix="/books", tags=["books"])
Store = Annotated[MemoryStore, Depends(get_store)]
Pagination = Annotated[PaginationParams, Depends(get_pagination)]


@router.get("", response_model=Page[BookRead], summary="List books")
def list_books(
    store: Store,
    pagination: Pagination,
    q: str | None = Query(default=None, max_length=120),
    genre: str | None = Query(default=None, max_length=40),
    available_only: bool = False,
    sort: Literal["title", "-title", "publication_year", "-publication_year"] = "title",
) -> Page[BookRead]:
    records = list(store.books.values())
    if q:
        needle = q.casefold()
        records = [book for book in records if needle in book.title.casefold()]
    if genre:
        records = [book for book in records if book.genre == genre]
    if available_only:
        records = [book for book in records if book.available]
    field = sort.removeprefix("-")
    records.sort(key=lambda book: getattr(book, field), reverse=sort.startswith("-"))
    start = (pagination.page - 1) * pagination.size
    return Page[BookRead](
        items=records[start : start + pagination.size],
        total=len(records),
        page=pagination.page,
        size=pagination.size,
    )


@router.get("/{book_id}", response_model=BookRead, responses={404: {"description": "Book not found"}})
def get_book(book_id: UUID, store: Store) -> Book:
    book = store.books.get(book_id)
    if book is None:
        raise HTTPException(status_code=404, detail="Book not found")
    return book


@router.post("", response_model=BookRead, status_code=status.HTTP_201_CREATED, responses={409: {"description": "ISBN already exists"}})
def create_book(payload: BookCreate, store: Store) -> Book:
    if any(book.isbn == payload.isbn for book in store.books.values()):
        raise HTTPException(status_code=409, detail="A book with this ISBN already exists")
    if payload.author_id not in store.authors:
        raise HTTPException(status_code=422, detail="The selected author does not exist")
    return store.create_book(payload)


@router.patch("/{book_id}", response_model=BookRead, responses={404: {"description": "Book not found"}, 409: {"description": "ISBN already exists"}})
def update_book(book_id: UUID, payload: BookUpdate, store: Store) -> Book:
    book = store.books.get(book_id)
    if book is None:
        raise HTTPException(status_code=404, detail="Book not found")
    values = payload.model_dump(exclude_unset=True)
    if "isbn" in values and any(other.id != book_id and other.isbn == values["isbn"] for other in store.books.values()):
        raise HTTPException(status_code=409, detail="A book with this ISBN already exists")
    if "author_id" in values and values["author_id"] not in store.authors:
        raise HTTPException(status_code=422, detail="The selected author does not exist")
    return store.update_book(book, payload)


@router.delete("/{book_id}", status_code=status.HTTP_204_NO_CONTENT, responses={404: {"description": "Book not found"}})
def delete_book(book_id: UUID, store: Store) -> Response:
    if store.books.pop(book_id, None) is None:
        raise HTTPException(status_code=404, detail="Book not found")
    return Response(status_code=status.HTTP_204_NO_CONTENT)
