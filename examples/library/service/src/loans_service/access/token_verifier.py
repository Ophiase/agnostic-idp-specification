from typing import cast

import jwt
from fastapi import HTTPException, status

from loans_service.access.caller import Caller
from loans_service.library_identity import LOANS_API, LoansApiToken


class TokenVerifier:
    """Checks a bearer token's signature, issuer, expiry and audience."""

    def __init__(self, issuer: str, keys: jwt.PyJWKClient) -> None:
        self._issuer = issuer
        self._keys = keys

    def caller(self, raw: str) -> Caller:
        try:
            key = self._keys.get_signing_key_from_jwt(raw).key
            claims = jwt.decode(
                raw, key, algorithms=["RS256"], audience=LOANS_API, issuer=self._issuer
            )
        except jwt.PyJWTError as error:
            raise HTTPException(status.HTTP_401_UNAUTHORIZED, str(error)) from error
        return Caller.of(cast(LoansApiToken, claims))
