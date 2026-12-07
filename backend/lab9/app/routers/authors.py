from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, HTTPException, Query, Response, status
from sqlalchemy import func, select
from sqlalchemy.orm import selectinload

from app.core.auth import LibrarianUser
from app.core.dependencies import Database, get_pagination
from app.models import Author, Book, Loan
from app.routers.books import as_book_read
from app.schemas.authors import AuthorCreate, AuthorRead, AuthorUpdate
from app.schemas.pagination import Page, PaginationParams
from app.routers.books import book_query

router = APIRouter(prefix="/authors", tags=["authors"])
Pagination = Annotated[PaginationParams, Depends(get_pagination)]


@router.get("", response_model=Page[AuthorRead], summary="List authors")
def list_authors(
    db: Database,
    pagination: Pagination,
    q: str | None = Query(default=None, max_length=120),
) -> Page[AuthorRead]:
    statement = select(Author)
    count_statement = select(func.count(Author.id))
    if q:
        statement = statement.where(Author.name.ilike(f"%{q}%"))
        count_statement = count_statement.where(Author.name.ilike(f"%{q}%"))
    total = db.scalar(count_statement) or 0
    authors = db.scalars(
        statement.order_by(Author.name, Author.id)
        .offset((pagination.page - 1) * pagination.size)
        .limit(pagination.size)
    ).all()
    return Page[AuthorRead](items=authors, total=total, page=pagination.page, size=pagination.size)


@router.get("/{author_id}", response_model=AuthorRead)
def get_author(author_id: UUID, db: Database) -> Author:
    author = db.get(Author, author_id)
    if author is None:
        raise HTTPException(status_code=404, detail="Author not found")
    return author


@router.post("", response_model=AuthorRead, status_code=status.HTTP_201_CREATED)
def create_author(payload: AuthorCreate, db: Database, librarian: LibrarianUser) -> Author:
    email = str(payload.email).casefold()
    if db.scalar(select(Author.id).where(func.lower(Author.email) == email)) is not None:
        raise HTTPException(status_code=409, detail="An author with this email already exists")
    author = Author(**payload.model_dump())
    db.add(author)
    db.commit()
    db.refresh(author)
    return author


@router.patch("/{author_id}", response_model=AuthorRead)
def update_author(author_id: UUID, payload: AuthorUpdate, db: Database, librarian: LibrarianUser) -> Author:
    author = db.get(Author, author_id)
    if author is None:
        raise HTTPException(status_code=404, detail="Author not found")
    values = payload.model_dump(exclude_unset=True)
    if "email" in values:
        email = str(values["email"]).casefold()
        if db.scalar(
            select(Author.id).where(func.lower(Author.email) == email, Author.id != author_id)
        ) is not None:
            raise HTTPException(status_code=409, detail="An author with this email already exists")
    for key, value in values.items():
        setattr(author, key, value)
    db.commit()
    db.refresh(author)
    return author


@router.delete("/{author_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_author(author_id: UUID, db: Database, librarian: LibrarianUser) -> Response:
    author = db.get(Author, author_id)
    if author is None:
        raise HTTPException(status_code=404, detail="Author not found")
    if author.books:
        raise HTTPException(status_code=409, detail="Remove the author's books first")
    db.delete(author)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/{author_id}/books", response_model=Page[dict])
def list_author_books(author_id: UUID, db: Database, pagination: Pagination) -> Page[dict]:
    if db.get(Author, author_id) is None:
        raise HTTPException(status_code=404, detail="Author not found")
    total = db.scalar(select(func.count(Book.id)).where(Book.author_id == author_id)) or 0
    books = db.scalars(
        book_query().where(Book.author_id == author_id)
        .order_by(Book.title, Book.id)
        .offset((pagination.page - 1) * pagination.size)
        .limit(pagination.size)
    ).unique().all()
    return Page[dict](
        items=[as_book_read(book).model_dump(mode="json") for book in books],
        total=total,
        page=pagination.page,
        size=pagination.size,
    )
