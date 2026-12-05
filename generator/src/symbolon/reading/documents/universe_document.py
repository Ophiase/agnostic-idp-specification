from typing import Literal

from pydantic import Field

from symbolon.model import ClaimName, UniverseName
from symbolon.reading.documents.claim_document import ClaimDocument
from symbolon.reading.documents.document_model import DocumentModel


class UniverseDocument(DocumentModel):
    symbolon: Literal["0.1"]
    name: UniverseName
    summary: str
    claims: dict[ClaimName, ClaimDocument] = Field(default_factory=dict)
