import os
from functools import cache
from typing import cast

import jwt
from fastapi import HTTPException, status

from loans_service.library_identity import LOANS_API, LoansApiToken


class TokenVerifier:
    """Checks a bearer token's signature, issuer, expiry and audience."""

    def __init__(self, issuer: str, keys: jwt.PyJWKSet) -> None:
        self._issuer = issuer
        self._keys = keys

    @staticmethod
    @cache
    def from_environment() -> TokenVerifier:
        keys = jwt.PyJWKClient(os.environ["LOANS_API_JWKS_URL"]).get_jwk_set()
        return TokenVerifier(os.environ["LOANS_API_ISSUER"], keys)

    def verify(self, raw: str) -> LoansApiToken:
        try:
            key = self._keys[jwt.get_unverified_header(raw)["kid"]]
            claims = jwt.decode(
                raw, key, algorithms=["RS256"], audience=LOANS_API, issuer=self._issuer
            )
        except (jwt.PyJWTError, KeyError) as error:
            raise HTTPException(status.HTTP_401_UNAUTHORIZED, str(error)) from error
        return cast(LoansApiToken, claims)
