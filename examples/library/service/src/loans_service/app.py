import os

import jwt
from fastapi import FastAPI

from loans_service.access import TokenVerifier
from loans_service.loan_book import LoanBook
from loans_service.loans_router import LoansRouter


class LoansApp:
    """The service, assembled from what it depends on."""

    @staticmethod
    def build(verifier: TokenVerifier, book: LoanBook) -> FastAPI:
        app = FastAPI(title="loans-api")
        app.include_router(LoansRouter(verifier, book).router)
        return app

    @classmethod
    def from_environment(cls) -> FastAPI:
        keys = jwt.PyJWKClient(os.environ["LOANS_API_JWKS_URL"])
        verifier = TokenVerifier(os.environ["LOANS_API_ISSUER"], keys)
        return cls.build(verifier, LoanBook.sample())
