from dataclasses import dataclass

from agnids.model.audience.status import Status
from agnids.model.names import RoleName


@dataclass(frozen=True, slots=True)
class Role:
    name: RoleName
    can: str
    includes: tuple[RoleName, ...] = ()
    status: Status = Status.LIVE
