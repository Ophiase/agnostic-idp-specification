from dataclasses import dataclass
from typing import Self
from uuid import UUID

from fastapi import HTTPException, status

from loans_service.library_identity import LoansApiRole, LoansApiToken


@dataclass(frozen=True, slots=True)
class Caller:
    """Who called, read once from a verified token."""

    subject: str
    client_id: str
    roles: frozenset[LoansApiRole]
    branch_id: UUID

    @classmethod
    def of(cls, token: LoansApiToken) -> Self:
        return cls(
            subject=token["sub"],
            client_id=token["client_id"],
            roles=LoansApiRole.expand(token["roles"]),
            branch_id=UUID(token["branch_id"]),
        )

    def require(self, role: LoansApiRole) -> None:
        if role not in self.roles:
            raise HTTPException(status.HTTP_403_FORBIDDEN, f"needs {role}")

    def require_branch(self, branch_id: UUID) -> None:
        if branch_id != self.branch_id:
            raise HTTPException(status.HTTP_403_FORBIDDEN, "another branch")
