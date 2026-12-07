from datetime import date
from uuid import UUID

from pydantic import BaseModel, model_validator


class LoanRequest(BaseModel):
    book_id: UUID
    due_date: date

    @model_validator(mode="after")
    def due_date_is_future(self) -> "LoanRequest":
        if self.due_date <= date.today():
            raise ValueError("Срок возврата должен быть позже сегодняшней даты")
        return self
