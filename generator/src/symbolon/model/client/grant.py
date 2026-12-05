from dataclasses import dataclass

from symbolon.model.names import AudienceName, RoleName


@dataclass(frozen=True, slots=True)
class Grant:
    audience: AudienceName
    roles: tuple[RoleName, ...]
