from dataclasses import dataclass

from symbolon.model.audience.status import Status
from symbolon.model.names import RoleName


@dataclass(frozen=True, slots=True)
class Role:
    name: RoleName
    can: str
    includes: tuple[RoleName, ...] = ()
    status: Status = Status.LIVE
