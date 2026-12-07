from datetime import date
from uuid import UUID, uuid4

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func, select

from app.core.auth import CurrentUser, require_librarian
from app.core.dependencies import Database
from app.models import Book, Loan, Profile
from app.schemas.loan_request import LoanRequest
from app.schemas.loans import LoanRead

router = APIRouter(prefix="/loans", tags=["loans"])


@router.post("", response_model=LoanRead, status_code=status.HTTP_201_CREATED)
def create_loan(payload: LoanRequest, db: Database, user: CurrentUser) -> Loan:
    profile = user.profile
    if profile is None:
        raise HTTPException(status_code=409, detail="Reader profile has not been created")
    with db.begin_nested():
        book = db.scalar(select(Book).where(Book.id == payload.book_id).with_for_update())
        if book is None:
            raise HTTPException(status_code=404, detail="Book not found")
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
            profile_id=profile.id,
            due_date=payload.due_date,
        )
        db.add(loan)
        db.flush()
        db.refresh(loan)
    db.commit()
    return loan


@router.get("/me", response_model=list[LoanRead])
def list_my_loans(db: Database, user: CurrentUser) -> list[Loan]:
    if user.profile is None:
        raise HTTPException(status_code=404, detail="Reader profile not found")
    return list(
        db.scalars(
            select(Loan).where(Loan.profile_id == user.profile.id).order_by(Loan.checked_out_at.desc())
        ).all()
    )


@router.post("/{loan_id}/return", response_model=LoanRead)
def return_loan(loan_id: UUID, db: Database, user: CurrentUser) -> Loan:
    loan = db.scalar(select(Loan).where(Loan.id == loan_id).with_for_update())
    if loan is None:
        raise HTTPException(status_code=404, detail="Loan not found")
    is_owner = user.profile is not None and loan.profile_id == user.profile.id
    is_librarian = user.role == "librarian"
    if not is_owner and not is_librarian:
        raise HTTPException(status_code=403, detail="You cannot return another reader's loan")
    if loan.returned_at is not None:
        raise HTTPException(status_code=409, detail="Loan has already been returned")
    loan.returned_at = date.today()
    db.commit()
    db.refresh(loan)
    return loan


@router.get("/", response_model=list[LoanRead], dependencies=[Depends(require_librarian)])
def list_all_loans(db: Database) -> list[Loan]:
    return list(db.scalars(select(Loan).order_by(Loan.checked_out_at.desc())).all())
