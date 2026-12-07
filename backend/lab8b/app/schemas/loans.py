from datetime import date
from uuid import UUID

from pydantic import BaseModel, Field, model_validator


class LoanCreate(BaseModel):
    book_id: UUID
    profile_id: int = Field(gt=0)
    due_date: date

    @model_validator(mode="after")
    def due_date_is_future(self) -> "LoanCreate":
        if self.due_date <= date.today():
            raise ValueError("Срок возврата должен быть позже сегодняшней даты")
        return self


class LoanRead(BaseModel):
    id: UUID
    book_id: UUID
    profile_id: int
    checked_out_at: date
    due_date: date
    returned_at: date | None
