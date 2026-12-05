from collections.abc import Mapping
from dataclasses import dataclass
from typing import Self

from agnids.model import ClaimValue, Declaration
from agnids.model.names import AudienceName, ClaimName, RoleName


@dataclass(frozen=True, slots=True)
class DevUser:
    """A user the declaration leaves out, seeded to hold one role of one audience."""

    audience: AudienceName
    role: RoleName
    claims: Mapping[ClaimName, ClaimValue]

    @classmethod
    def for_declaration(cls, declaration: Declaration) -> tuple[Self, ...]:
        claims = {claim.name: claim.example for claim in declaration.claims}
        return tuple(
            cls(audience.name, role.name, claims)
            for audience in declaration.audiences
            for role in audience.roles
        )

    @property
    def username(self) -> str:
        return f"{self.audience}-{self.role}"

    @property
    def password(self) -> str:
        return self.username

    @property
    def attributes(self) -> dict[str, list[str]]:
        return {
            name: list(value) if isinstance(value, tuple) else [str(value)]
            for name, value in self.claims.items()
        }
