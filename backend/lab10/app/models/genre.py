from typing import TYPE_CHECKING

from sqlalchemy import BigInteger, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.book import book_genres

if TYPE_CHECKING:
    from app.models.book import Book


class Genre(Base):
    __tablename__ = "genres"
    __table_args__ = (
        UniqueConstraint("slug", name="uq_genres_slug"),
        UniqueConstraint("name", name="uq_genres_name"),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    slug: Mapped[str] = mapped_column(String(40), nullable=False)
    name: Mapped[str] = mapped_column(String(80), nullable=False)
    books: Mapped[list["Book"]] = relationship(
        secondary=book_genres, back_populates="genres", lazy="selectin"
    )
