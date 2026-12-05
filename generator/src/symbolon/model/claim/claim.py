from dataclasses import dataclass

from symbolon.model.claim.claim_format import ClaimFormat
from symbolon.model.claim.claim_type import ClaimType
from symbolon.model.names import ClaimName

type ClaimValue = str | int | bool | tuple[str, ...]


@dataclass(frozen=True, slots=True)
class Claim:
    name: ClaimName
    summary: str
    type: ClaimType
    example: ClaimValue
    format: ClaimFormat | None = None
