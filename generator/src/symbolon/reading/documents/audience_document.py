from pydantic import Field

from symbolon.model import Audience, AudienceName, ClaimName, RoleName, Status
from symbolon.reading.documents.document_model import DocumentModel
from symbolon.reading.documents.role_document import RoleDocument


class AudienceDocument(DocumentModel):
    summary: str
    roles: dict[RoleName, RoleDocument] = Field(min_length=1)
    reads: tuple[ClaimName, ...] = ()
    default_role: RoleName | None = None
    status: Status = Status.LIVE

    def audience(self, name: AudienceName) -> Audience:
        return Audience(
            name=name,
            summary=self.summary,
            roles=tuple(role.role(role_name) for role_name, role in self.roles.items()),
            reads=self.reads,
            default_role=self.default_role,
            status=self.status,
        )
