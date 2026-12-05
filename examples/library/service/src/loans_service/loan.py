from datetime import date
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class Loan(BaseModel):
    model_config = ConfigDict(frozen=True)

    id: int
    title: str
    borrower: str
    branch_id: UUID
    due: date
    returned: bool = False
