from datetime import date
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Security
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from loans_service.access import Caller, TokenVerifier
from loans_service.library_identity import LoansApiRole as Role
from loans_service.loan import Loan
from loans_service.loan_book import LoanBook

type Credential = Annotated[HTTPAuthorizationCredentials, Security(HTTPBearer())]


class LoansRouter:
    """The routes of loans-api, each one naming the role it needs."""

    def __init__(self, verifier: TokenVerifier, book: LoanBook) -> None:
        self._verifier = verifier
        self._book = book
        self.router = APIRouter(tags=["Loans"])
        self.router.add_api_route("/loans/mine", self.mine, methods=["GET"])
        self.router.add_api_route("/loans/overdue", self.overdue, methods=["GET"])
        self.router.add_api_route("/branches/{branch_id}/loans", self.at_branch, methods=["GET"])
        self.router.add_api_route("/loans/{loan_id}/return", self.take_back, methods=["POST"])

    def mine(self, credential: Credential) -> list[Loan]:
        caller = self._caller(credential)
        caller.require(Role.MEMBER)
        return self._book.borrowed_by(caller.subject)

    def overdue(self, credential: Credential) -> list[Loan]:
        self._caller(credential).require(Role.AUDITOR)
        return self._book.overdue(date.today())

    def at_branch(self, branch_id: UUID, credential: Credential) -> list[Loan]:
        caller = self._caller(credential)
        caller.require(Role.LIBRARIAN)
        caller.require_branch(branch_id)
        return self._book.at(branch_id)

    def take_back(self, loan_id: int, credential: Credential) -> Loan:
        caller = self._caller(credential)
        caller.require(Role.LIBRARIAN)
        caller.require_branch(self._book.get(loan_id).branch_id)
        return self._book.take_back(loan_id)

    def _caller(self, credential: Credential) -> Caller:
        return self._verifier.caller(credential.credentials)
