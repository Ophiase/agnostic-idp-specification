import base64
import hashlib
import secrets
from dataclasses import dataclass
from typing import Self


@dataclass(frozen=True, slots=True)
class Pkce:
    """One RFC 7636 verifier, and the S256 challenge the authorization request carries."""

    verifier: str

    @classmethod
    def generated(cls) -> Self:
        return cls(secrets.token_urlsafe(48))

    @property
    def challenge_parameters(self) -> dict[str, str]:
        digest = hashlib.sha256(self.verifier.encode()).digest()
        challenge = base64.urlsafe_b64encode(digest).rstrip(b"=").decode()
        return {"code_challenge": challenge, "code_challenge_method": "S256"}
