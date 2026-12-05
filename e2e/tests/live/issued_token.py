from dataclasses import dataclass
from typing import Any

import jwt

from agnids.model import ClientId
from agnids.model.names import AudienceName, RoleName


@dataclass(frozen=True, slots=True)
class IssuedToken:
    """A token a live provider issued, and what the declaration granted its holder."""

    audience: AudienceName
    client_id: ClientId
    user: str | None
    granted: tuple[RoleName, ...]
    raw: str

    @property
    def for_machine(self) -> bool:
        return self.user is None

    @property
    def label(self) -> str:
        return f"{self.audience}:{self.user or self.client_id}"

    @property
    def claims(self) -> dict[str, Any]:
        return jwt.decode(self.raw, options={"verify_signature": False})

    @property
    def roles(self) -> frozenset[str]:
        return frozenset(self.claims["roles"])
