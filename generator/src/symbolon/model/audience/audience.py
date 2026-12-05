from dataclasses import dataclass

from symbolon.model.audience.role import Role
from symbolon.model.audience.status import Status
from symbolon.model.names import AudienceName, ClaimName, RoleName


@dataclass(frozen=True, slots=True)
class Audience:
    name: AudienceName
    summary: str
    roles: tuple[Role, ...]
    reads: tuple[ClaimName, ...] = ()
    default_role: RoleName | None = None
    status: Status = Status.LIVE

    @property
    def role_names(self) -> tuple[RoleName, ...]:
        return tuple(role.name for role in self.roles)

    def role(self, name: RoleName) -> Role:
        return next(role for role in self.roles if role.name == name)

    def implied(self, name: RoleName) -> tuple[RoleName, ...]:
        """The role and every role it includes, transitively, in declaration order."""
        reached = {name}
        pending = [name]
        while pending:
            for included in self.role(pending.pop()).includes:
                if included not in reached:
                    reached.add(included)
                    pending.append(included)
        return tuple(role for role in self.role_names if role in reached)
