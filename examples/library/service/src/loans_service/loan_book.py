from datetime import date
from typing import Self
from uuid import UUID

from fastapi import HTTPException, status

from loans_service.loan import Loan


class LoanBook:
    """The loans of every branch, in memory."""

    def __init__(self, loans: list[Loan]) -> None:
        self._loans = {loan.id: loan for loan in loans}

    @classmethod
    def sample(cls) -> Self:
        central = UUID("6f1c2b7e-3d0a-4c55-9a51-0f2a8e4b9d13")
        harbour = UUID("0b6d4c1a-8e2f-4f3a-9c7d-5a1e2b3c4d5f")
        return cls([
            Loan(
                id=1,
                title="Middlemarch",
                borrower="user-of-library-web",
                branch_id=central,
                due=date(2026, 1, 15),
            ),
            Loan(
                id=2,
                title="Moby-Dick",
                borrower="user-of-library-web",
                branch_id=central,
                due=date(2099, 1, 1),
            ),
            Loan(
                id=3,
                title="Persuasion",
                borrower="someone-else",
                branch_id=harbour,
                due=date(2099, 1, 1),
            ),
        ])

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
