"""Add the measured catalog and open-loan indexes."""
from alembic import op

revision = "0002_indexes"
down_revision = "0001_initial"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute(
        "CREATE INDEX ix_books_availability_year "
        "ON books (publication_year DESC, id) INCLUDE (title, author_id)"
    )
    op.execute(
        "CREATE INDEX ix_loans_open_due_date ON loans (due_date, profile_id) "
        "WHERE returned_at IS NULL"
    )


def downgrade() -> None:
    op.drop_index("ix_loans_open_due_date", table_name="loans")
    op.drop_index("ix_books_availability_year", table_name="books")
