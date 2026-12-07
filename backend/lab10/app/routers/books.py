from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy import func, or_, select
from sqlalchemy.orm import joinedload, selectinload

from app.core.auth import LibrarianUser
from app.core.dependencies import Database, get_pagination
from app.models import Author, Book, Genre, Loan
from app.schemas.books import BookCreate, BookRead, BookUpdate, SortOrder
from app.schemas.pagination import Page, PaginationParams

router = APIRouter(prefix="/books", tags=["books"])
Pagination = Annotated[PaginationParams, Depends(get_pagination)]


def as_book_read(book: Book) -> BookRead:
    open_loans = sum(loan.returned_at is None for loan in book.loans)
    return BookRead(
        id=book.id,
        title=book.title,
        author_id=book.author_id,
        genres=[genre.slug for genre in book.genres],
        isbn=book.isbn,
        publication_year=book.publication_year,
        available=book.total_copies > open_loans,
        total_copies=book.total_copies,
    )


def book_query():
    return select(Book).options(
        joinedload(Book.author), selectinload(Book.genres), selectinload(Book.loans)
    )


@router.get("", response_model=Page[BookRead], summary="List and filter books")
def list_books(
    db: Database,
    pagination: Pagination,
    q: str | None = Query(default=None, max_length=120),
    genre: str | None = Query(default=None, max_length=40),
    available_only: bool = False,
    sort: SortOrder = "title",
) -> Page[BookRead]:
    open_loans = (
        select(func.count(Loan.id))
        .where(Loan.book_id == Book.id, Loan.returned_at.is_(None))
        .correlate(Book)
        .scalar_subquery()
    )
    criteria = []
    if q:
        pattern = f"%{q}%"
        criteria.append(or_(Book.title.ilike(pattern), Book.author.has(Author.name.ilike(pattern))))
    if genre:
        criteria.append(Book.genres.any(Genre.slug == genre))
    if available_only:
        criteria.append(Book.total_copies > open_loans)
    count_statement = select(func.count(Book.id)).where(*criteria)
    total = db.scalar(count_statement) or 0
    field_name = sort.removeprefix("-")
    order_field = Book.title if field_name == "title" else Book.publication_year
    statement = (
        book_query()
        .where(*criteria)
        .order_by(order_field.desc() if sort.startswith("-") else order_field.asc(), Book.id)
        .offset((pagination.page - 1) * pagination.size)
        .limit(pagination.size)
    )
    books = db.scalars(statement).unique().all()
    return Page[BookRead](
        items=[as_book_read(book) for book in books],
        total=total,
        page=pagination.page,
        size=pagination.size,
    )


@router.get("/{book_id}", response_model=BookRead, responses={404: {"description": "Book not found"}})
def get_book(book_id: UUID, db: Database) -> BookRead:
    book = db.scalar(book_query().where(Book.id == book_id))
    if book is None:
        raise HTTPException(status_code=404, detail="Book not found")
    return as_book_read(book)


@router.post("", response_model=BookRead, status_code=status.HTTP_201_CREATED)
def create_book(payload: BookCreate, db: Database, librarian: LibrarianUser) -> BookRead:
    author = db.get(Author, payload.author_id)
    genres = db.scalars(select(Genre).where(Genre.id.in_(payload.genre_ids))).all()
    if author is None:
        raise HTTPException(status_code=422, detail="The selected author does not exist")
    if len(genres) != len(payload.genre_ids):
        raise HTTPException(status_code=422, detail="One or more genres do not exist")
    if db.scalar(select(Book.id).where(Book.isbn == payload.isbn)) is not None:
        raise HTTPException(status_code=409, detail="A book with this ISBN already exists")
    book = Book(
        title=payload.title,
        author=author,
        genres=list(genres),
        isbn=payload.isbn,
        publication_year=payload.publication_year,
        total_copies=payload.total_copies,
    )
    db.add(book)
    db.commit()
    db.refresh(book)
    return as_book_read(db.scalar(book_query().where(Book.id == book.id)))


@router.patch("/{book_id}", response_model=BookRead)
def update_book(book_id: UUID, payload: BookUpdate, db: Database, librarian: LibrarianUser) -> BookRead:
    book = db.scalar(book_query().where(Book.id == book_id))
    if book is None:
        raise HTTPException(status_code=404, detail="Book not found")
    values = payload.model_dump(exclude_unset=True)
    if "author_id" in values:
        author = db.get(Author, values.pop("author_id"))
        if author is None:
            raise HTTPException(status_code=422, detail="The selected author does not exist")
        book.author = author
    if "genre_ids" in values:
        genre_ids = values.pop("genre_ids")
        genres = db.scalars(select(Genre).where(Genre.id.in_(genre_ids))).all()
        if len(genres) != len(genre_ids):
            raise HTTPException(status_code=422, detail="One or more genres do not exist")
        book.genres = list(genres)
    if "isbn" in values and db.scalar(
        select(Book.id).where(Book.isbn == values["isbn"], Book.id != book_id)
    ) is not None:
        raise HTTPException(status_code=409, detail="A book with this ISBN already exists")
    for key, value in values.items():
        setattr(book, key, value)
    db.commit()
    return as_book_read(db.scalar(book_query().where(Book.id == book_id)))


@router.delete("/{book_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_book(book_id: UUID, db: Database, librarian: LibrarianUser) -> Response:
    book = db.get(Book, book_id)
    if book is None:
        raise HTTPException(status_code=404, detail="Book not found")
    if db.scalar(select(Loan.id).where(Loan.book_id == book_id).limit(1)) is not None:
        raise HTTPException(status_code=409, detail="A book with loan history cannot be deleted")
    db.delete(book)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
