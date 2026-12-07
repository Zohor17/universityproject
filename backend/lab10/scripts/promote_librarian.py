import argparse

from sqlalchemy import func, select

from app.db.session import SessionLocal
from app.models import User


def main() -> None:
    parser = argparse.ArgumentParser(description="Promote an existing BookNest user to librarian")
    parser.add_argument("email", help="Email of the existing user")
    email = parser.parse_args().email.casefold()
    with SessionLocal() as session:
        user = session.scalar(select(User).where(func.lower(User.email) == email))
        if user is None:
            parser.error("No registered user has that email")
        user.role = "librarian"
        session.commit()
    print(f"Promoted {email} to librarian")


if __name__ == "__main__":
    main()
