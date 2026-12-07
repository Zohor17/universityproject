from datetime import datetime
from typing import TYPE_CHECKING
from uuid import UUID, uuid4

from sqlalchemy import CheckConstraint, DateTime, String, Text, UniqueConstraint, Uuid, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.models.book import Book


class Author(Base):
    __tablename__ = "authors"
    __table_args__ = (
        UniqueConstraint("email", name="uq_authors_email"),
        CheckConstraint("length(trim(name)) >= 2", name="ck_authors_name"),
        CheckConstraint(
            "biography IS NULL OR length(biography) <= 4000",
            name="ck_authors_biography",
        ),
    )

    id: Mapped[UUID] = mapped_column(Uuid, primary_key=True, default=uuid4)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    email: Mapped[str] = mapped_column(String(254), nullable=False)
    biography: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    books: Mapped[list["Book"]] = relationship(back_populates="author", lazy="selectin")
