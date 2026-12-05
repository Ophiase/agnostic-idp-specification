from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from loans_service.library_identity import LoansApiRole, LoansApiToken
from loans_service.token_verifier import TokenVerifier


class Requires:
    """A route's guard: a verified loans-api token holding one of these roles."""

    def __init__(self, *roles: LoansApiRole) -> None:
        self._roles = frozenset(roles)

    def __call__(
        self,
        bearer: Annotated[HTTPAuthorizationCredentials, Depends(HTTPBearer())],
        verifier: Annotated[TokenVerifier, Depends(TokenVerifier.from_environment)],
    ) -> LoansApiToken:
        token = verifier.verify(bearer.credentials)
        if not self._roles & LoansApiRole.expand(token["roles"]):
            raise HTTPException(status.HTTP_403_FORBIDDEN, f"needs {sorted(self._roles)}")
        return token
