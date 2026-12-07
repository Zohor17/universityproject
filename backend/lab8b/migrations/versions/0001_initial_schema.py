"""Create the BookNest relational schema."""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "0001_initial"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "authors",
        sa.Column("id", postgresql.UUID(as_uuid=True), server_default=sa.text("gen_random_uuid()"), primary_key=True),
        sa.Column("name", sa.String(120), nullable=False),
        sa.Column("email", sa.String(254), nullable=False),
        sa.Column("biography", sa.Text()),
        sa.UniqueConstraint("email", name="uq_authors_email"),
        sa.CheckConstraint("length(trim(name)) >= 2", name="ck_authors_name"),
        sa.CheckConstraint("biography IS NULL OR length(biography) <= 4000", name="ck_authors_biography"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_table(
        "genres",
        sa.Column("id", sa.BigInteger(), sa.Identity(), primary_key=True),
        sa.Column("slug", sa.String(40), nullable=False),
        sa.Column("name", sa.String(80), nullable=False),
        sa.UniqueConstraint("slug", name="uq_genres_slug"),
        sa.UniqueConstraint("name", name="uq_genres_name"),
    )
    op.create_table(
        "users",
        sa.Column("id", postgresql.UUID(as_uuid=True), server_default=sa.text("gen_random_uuid()"), primary_key=True),
        sa.Column("email", sa.String(254), nullable=False, unique=True),
        sa.Column("password_hash", sa.String(255), nullable=False),
        sa.Column("role", sa.String(20), nullable=False, server_default="member"),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.CheckConstraint("role IN ('member', 'librarian')", name="ck_users_role"),
    )
    op.create_table(
        "profiles",
        sa.Column("id", sa.BigInteger(), sa.Identity(), primary_key=True),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("display_name", sa.String(120), nullable=False),
        sa.Column("phone", sa.String(32)),
        sa.Column("joined_at", sa.Date(), server_default=sa.func.current_date(), nullable=False),
        sa.UniqueConstraint("user_id", name="uq_profiles_user_id"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.CheckConstraint("length(trim(display_name)) >= 2", name="ck_profiles_display_name"),
    )
    op.create_table(
        "books",
        sa.Column("id", postgresql.UUID(as_uuid=True), server_default=sa.text("gen_random_uuid()"), primary_key=True),
        sa.Column("author_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("isbn", sa.String(13), nullable=False, unique=True),
        sa.Column("title", sa.String(160), nullable=False),
        sa.Column("publication_year", sa.SmallInteger(), nullable=False),
        sa.Column("total_copies", sa.SmallInteger(), nullable=False, server_default="1"),
        sa.ForeignKeyConstraint(["author_id"], ["authors.id"], ondelete="RESTRICT"),
        sa.CheckConstraint("isbn ~ '^[0-9]{13}$'", name="ck_books_isbn"),
        sa.CheckConstraint("length(trim(title)) >= 3", name="ck_books_title"),
        sa.CheckConstraint("publication_year BETWEEN 1450 AND 2100", name="ck_books_year"),
        sa.CheckConstraint("total_copies BETWEEN 1 AND 1000", name="ck_books_copies"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_table(
        "book_genres",
        sa.Column("book_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("genre_id", sa.BigInteger(), nullable=False),
        sa.ForeignKeyConstraint(["book_id"], ["books.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["genre_id"], ["genres.id"], ondelete="RESTRICT"),
        sa.PrimaryKeyConstraint("book_id", "genre_id", name="pk_book_genres"),
    )
    op.create_table(
        "loans",
        sa.Column("id", postgresql.UUID(as_uuid=True), server_default=sa.text("gen_random_uuid()"), primary_key=True),
        sa.Column("book_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("profile_id", sa.BigInteger(), nullable=False),
        sa.Column("checked_out_at", sa.Date(), nullable=False, server_default=sa.func.current_date()),
        sa.Column("due_date", sa.Date(), nullable=False),
        sa.Column("returned_at", sa.Date()),
        sa.ForeignKeyConstraint(["book_id"], ["books.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["profile_id"], ["profiles.id"], ondelete="RESTRICT"),
        sa.CheckConstraint("due_date >= checked_out_at", name="ck_loans_due_date"),
        sa.CheckConstraint("returned_at IS NULL OR returned_at >= checked_out_at", name="ck_loans_returned_at"),
    )


def downgrade() -> None:
    op.drop_table("loans")
    op.drop_table("book_genres")
    op.drop_table("books")
    op.drop_table("profiles")
    op.drop_table("users")
    op.drop_table("genres")
    op.drop_table("authors")
