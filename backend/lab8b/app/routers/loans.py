from uuid import UUID, uuid4

from datetime import date

from fastapi import APIRouter, HTTPException, Response, status
from sqlalchemy import func, select

from app.core.dependencies import Database
from app.models import Book, Loan, Profile
from app.schemas.loans import LoanCreate, LoanRead

router = APIRouter(prefix="/loans", tags=["loans"])


@router.post("", response_model=LoanRead, status_code=status.HTTP_201_CREATED)
def create_loan(payload: LoanCreate, db: Database) -> Loan:
    with db.begin():
        book = db.scalar(select(Book).where(Book.id == payload.book_id).with_for_update())
        if book is None:
            raise HTTPException(status_code=404, detail="Book not found")
        if db.get(Profile, payload.profile_id) is None:
            raise HTTPException(status_code=404, detail="Reader profile not found")
        open_count = db.scalar(
            select(func.count(Loan.id)).where(
                Loan.book_id == payload.book_id, Loan.returned_at.is_(None)
            )
        ) or 0
        if open_count >= book.total_copies:
            raise HTTPException(status_code=409, detail="No copies are currently available")
        loan = Loan(
            id=uuid4(),
            book_id=payload.book_id,
            profile_id=payload.profile_id,
            due_date=payload.due_date,
        )
        db.add(loan)
        db.flush()
        db.refresh(loan)
    return loan


@router.post("/{loan_id}/return", response_model=LoanRead)
def return_loan(loan_id: UUID, db: Database) -> Loan:
    loan = db.get(Loan, loan_id)
    if loan is None:
        raise HTTPException(status_code=404, detail="Loan not found")
    if loan.returned_at is not None:
        raise HTTPException(status_code=409, detail="Loan has already been returned")
    loan.returned_at = date.today()
    db.commit()
    db.refresh(loan)
    return loan
