from dataclasses import dataclass
from pathlib import Path

import yaml
from pydantic import ValidationError

from symbolon.model import AudienceName, ClientId, Declaration
from symbolon.reading.conformance import JsonSchemas, Kind
from symbolon.reading.declaration_error import DeclarationError
from symbolon.reading.documents import (
    AudienceDocument,
    ClientDocument,
    DocumentModel,
    UniverseDocument,
)


@dataclass(frozen=True, slots=True)
class UniverseFolder:
    """An identity/ folder: universe.yaml, audiences/*.yaml, clients/*.yaml."""

    path: Path
    schemas: JsonSchemas

    def read(self) -> Declaration:
        universe = self._load(Kind.UNIVERSE, UniverseDocument, self.path / "universe.yaml")
        return Declaration(
            universes=(universe.name,),
            claims=tuple(claim.claim(name) for name, claim in universe.claims.items()),
            audiences=tuple(
                self._load(Kind.AUDIENCE, AudienceDocument, file).audience(AudienceName(file.stem))
                for file in self._files("audiences")
            ),
            clients=tuple(
                self._load(Kind.CLIENT, ClientDocument, file).client(ClientId(file.stem))
                for file in self._files("clients")
            ),
        )

    def _files(self, folder: str) -> tuple[Path, ...]:
        return tuple(sorted((self.path / folder).glob("*.yaml")))

    def _load[Document: DocumentModel](
        self, kind: Kind, model: type[Document], file: Path
    ) -> Document:
        raw = yaml.safe_load(file.read_text()) or {}
        self.schemas.validate(kind, raw, file)
        try:
            return model.model_validate(raw)
        except ValidationError as error:
            raise DeclarationError((f"{file}: {error}",)) from error
