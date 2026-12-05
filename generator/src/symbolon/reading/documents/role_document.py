from symbolon.model import Role, RoleName, Status
from symbolon.reading.documents.document_model import DocumentModel


class RoleDocument(DocumentModel):
    can: str
    includes: tuple[RoleName, ...] = ()
    status: Status = Status.LIVE

    def role(self, name: RoleName) -> Role:
        return Role(name=name, can=self.can, includes=self.includes, status=self.status)
