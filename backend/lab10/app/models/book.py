from datetime import datetime
from typing import TYPE_CHECKING
from uuid import UUID, uuid4

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    DateTime,
    ForeignKey,
    SmallInteger,
    String,
    Table,
    Column,
    Uuid,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.models.author import Author
    from app.models.genre import Genre
    from app.models.loan import Loan

book_genres = Table(
    "book_genres",
    Base.metadata,
    Column("book_id", Uuid, ForeignKey("books.id", ondelete="CASCADE"), primary_key=True),
    Column("genre_id", BigInteger, ForeignKey("genres.id", ondelete="RESTRICT"), primary_key=True),
)


class Book(Base):
    __tablename__ = "books"
    __table_args__ = (
        CheckConstraint("isbn ~ '^[0-9]{13}$'", name="ck_books_isbn"),
        CheckConstraint("length(trim(title)) >= 3", name="ck_books_title"),
        CheckConstraint("publication_year BETWEEN 1450 AND 2100", name="ck_books_year"),
        CheckConstraint("total_copies BETWEEN 1 AND 1000", name="ck_books_copies"),
    )

    id: Mapped[UUID] = mapped_column(Uuid, primary_key=True, default=uuid4)
    author_id: Mapped[UUID] = mapped_column(
        Uuid, ForeignKey("authors.id", ondelete="RESTRICT"), nullable=False
    )
    isbn: Mapped[str] = mapped_column(String(13), nullable=False, unique=True)
    title: Mapped[str] = mapped_column(String(160), nullable=False)
    publication_year: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    total_copies: Mapped[int] = mapped_column(
        SmallInteger, default=1, server_default="1", nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    author: Mapped["Author"] = relationship(back_populates="books", lazy="joined")
    genres: Mapped[list["Genre"]] = relationship(
        secondary=book_genres, back_populates="books", lazy="selectin"
    )
    loans: Mapped[list["Loan"]] = relationship(back_populates="book", lazy="selectin")
