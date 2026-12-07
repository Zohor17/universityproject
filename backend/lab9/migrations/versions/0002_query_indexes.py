"""Add the measured catalog and open-loan indexes."""
from alembic import op

revision = "0002_indexes"
down_revision = "0001_initial"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_index(
        "ix_books_availability_year",
        "books",
        ["publication_year", "id"],
        postgresql_ops={"publication_year": "DESC"},
        postgresql_include=["title", "author_id"],
    )
    op.create_index(
        "ix_loans_open_due_date",
        "loans",
        ["due_date", "profile_id"],
        postgresql_where=__import__("sqlalchemy").text("returned_at IS NULL"),
    )


def downgrade() -> None:
    op.drop_index("ix_loans_open_due_date", table_name="loans")
    op.drop_index("ix_books_availability_year", table_name="books")
