from typing import Literal

from pydantic import Field

from agnids.model import ClaimName, UniverseName
from agnids.reading.documents.claim_document import ClaimDocument
from agnids.reading.documents.document_model import DocumentModel


class UniverseDocument(DocumentModel):
    agnids: Literal["0.1"]
    name: UniverseName
    summary: str
    claims: dict[ClaimName, ClaimDocument] = Field(default_factory=dict)
