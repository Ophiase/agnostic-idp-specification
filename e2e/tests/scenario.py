from collections.abc import Iterable
from dataclasses import dataclass

from live import IssuedToken

from agnids.model.names import AudienceName, RoleName


@dataclass(frozen=True, slots=True)
class Scenario:
    """A call to the service with the narrowest token holding one role, and the status it gets."""

    audience: AudienceName
    role: RoleName
    method: str
    path: str
    status: int

    @property
    def label(self) -> str:
        return f"{self.role}@{self.audience} {self.method} {self.path} -> {self.status}"

    def token(self, tokens: Iterable[IssuedToken]) -> IssuedToken | None:
        holding = [
            token
            for token in tokens
            if token.audience == self.audience and self.role in token.roles
        ]
        return min(holding, key=lambda token: len(token.roles), default=None)
