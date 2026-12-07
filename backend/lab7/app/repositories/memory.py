from dataclasses import dataclass
from uuid import UUID, uuid4

from app.schemas.authors import AuthorCreate, AuthorUpdate
from app.schemas.books import BookCreate, BookUpdate


@dataclass
class Author:
    id: UUID
    name: str
    email: str
    biography: str | None


@dataclass
class Book:
    id: UUID
    title: str
    author_id: UUID
    genre: str
    isbn: str
    publication_year: int
    available: bool
    total_copies: int


class MemoryStore:
    def __init__(self) -> None:
        self.authors: dict[UUID, Author] = {}
        self.books: dict[UUID, Book] = {}

    def create_author(self, values: AuthorCreate) -> Author:
        record = Author(id=uuid4(), **values.model_dump())
        self.authors[record.id] = record
        return record

    def update_author(self, record: Author, values: AuthorUpdate) -> Author:
        for key, value in values.model_dump(exclude_unset=True).items():
            setattr(record, key, value)
        return record

    def create_book(self, values: BookCreate) -> Book:
        record = Book(id=uuid4(), **values.model_dump())
        self.books[record.id] = record
        return record

    def update_book(self, record: Book, values: BookUpdate) -> Book:
        for key, value in values.model_dump(exclude_unset=True).items():
            setattr(record, key, value)
        return record
