from datetime import date
from uuid import UUID

from fastapi import HTTPException, status

from loans_service.loan import Loan


class LoanBook:
    """The loans of every branch, in memory."""

    def __init__(self, loans: list[Loan]) -> None:
        self._loans = {loan.id: loan for loan in loans}

    def borrowed_by(self, subject: str) -> list[Loan]:
        return [loan for loan in self._loans.values() if loan.borrower == subject]

    def at(self, branch_id: UUID) -> list[Loan]:
        return [loan for loan in self._loans.values() if loan.branch_id == branch_id]

    def overdue(self, today: date) -> list[Loan]:
        return [loan for loan in self._loans.values() if not loan.returned and loan.due < today]

    def get(self, loan_id: int) -> Loan:
        if loan_id not in self._loans:
            raise HTTPException(status.HTTP_404_NOT_FOUND, f"no loan {loan_id}")
        return self._loans[loan_id]

    def take_back(self, loan_id: int) -> Loan:
        self._loans[loan_id] = self.get(loan_id).model_copy(update={"returned": True})
        return self._loans[loan_id]
