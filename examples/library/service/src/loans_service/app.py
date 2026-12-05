from datetime import date
from typing import Annotated
from uuid import UUID

from fastapi import Depends, FastAPI, HTTPException, status

from loans_service.library_identity import LoansApiRole as Role
from loans_service.library_identity import LoansApiToken
from loans_service.loan import Loan
from loans_service.loans import LOANS
from loans_service.requires import Requires

Member = Annotated[LoansApiToken, Depends(Requires(Role.MEMBER))]
Librarian = Annotated[LoansApiToken, Depends(Requires(Role.LIBRARIAN))]
Auditor = Annotated[LoansApiToken, Depends(Requires(Role.AUDITOR))]

app = FastAPI(title="loans-api")


@app.get("/loans/mine")
def my_loans(token: Member) -> list[Loan]:
    return [loan for loan in LOANS.values() if loan.borrower == token["sub"]]


@app.get("/branches/{branch_id}/loans")
def branch_loans(branch_id: UUID, token: Librarian) -> list[Loan]:
    if UUID(token["branch_id"]) != branch_id:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "another branch")
    return [loan for loan in LOANS.values() if loan.branch_id == branch_id]


@app.post("/loans/{loan_id}/return")
def take_back(loan_id: int, token: Librarian) -> Loan:
    loan = LOANS.get(loan_id)
    if loan is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND)
    if UUID(token["branch_id"]) != loan.branch_id:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "another branch")
    LOANS[loan_id] = loan.model_copy(update={"returned": True})
    return LOANS[loan_id]


@app.get("/loans/overdue")
def overdue(_: Auditor) -> list[Loan]:
    return [loan for loan in LOANS.values() if not loan.returned and loan.due < date.today()]
