from datetime import date
from uuid import UUID

from loans_service.loan import Loan

CENTRAL = UUID("6f1c2b7e-3d0a-4c55-9a51-0f2a8e4b9d13")
HARBOUR = UUID("0b6d4c1a-8e2f-4f3a-9c7d-5a1e2b3c4d5f")

LONG_AGO = date(2026, 1, 15)
LATER = date(2099, 1, 1)

LOANS: dict[int, Loan] = {
    1: Loan(id=1, title="Middlemarch", borrower="member-1", branch_id=CENTRAL, due=LONG_AGO),
    2: Loan(id=2, title="Moby-Dick", borrower="member-2", branch_id=CENTRAL, due=LATER),
    3: Loan(id=3, title="Persuasion", borrower="member-1", branch_id=HARBOUR, due=LATER),
}
