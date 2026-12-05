from dataclasses import dataclass
from typing import Self

from symbolon.model.audience import Audience
from symbolon.model.claim.claim import Claim
from symbolon.model.client import Client
from symbolon.model.names import AudienceName, ClaimName, UniverseName


@dataclass(frozen=True, slots=True)
class Declaration:
    """What one or several universes need from any identity provider."""

    universes: tuple[UniverseName, ...]
    claims: tuple[Claim, ...]
    audiences: tuple[Audience, ...]
    clients: tuple[Client, ...]

    @property
    def name(self) -> UniverseName:
        return UniverseName("-".join(self.universes))

    def audience(self, name: AudienceName) -> Audience:
        return next(audience for audience in self.audiences if audience.name == name)

    def claim(self, name: ClaimName) -> Claim:
        return next(claim for claim in self.claims if claim.name == name)

    def union(self, other: Self) -> Self:
        return type(self)(
            universes=self.universes + other.universes,
            claims=self.claims + other.claims,
            audiences=self.audiences + other.audiences,
            clients=self.clients + other.clients,
        )
