from dataclasses import dataclass

from agnids.model.names import AudienceName, RoleName


@dataclass(frozen=True, slots=True)
class Grant:
    audience: AudienceName
    roles: tuple[RoleName, ...]
