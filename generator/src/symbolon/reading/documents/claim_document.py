from symbolon.model import Claim, ClaimFormat, ClaimName, ClaimType
from symbolon.reading.documents.document_model import DocumentModel


class ClaimDocument(DocumentModel):
    summary: str
    type: ClaimType
    example: str | int | bool | tuple[str, ...]
    format: ClaimFormat | None = None

    def claim(self, name: ClaimName) -> Claim:
        return Claim(
            name=name,
            summary=self.summary,
            type=self.type,
            example=self.example,
            format=self.format,
        )
