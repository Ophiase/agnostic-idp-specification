from collections.abc import Sequence
from dataclasses import dataclass, field
from functools import reduce
from pathlib import Path

from symbolon.model import Declaration
from symbolon.reading.conformance import JsonSchemas
from symbolon.reading.consistency import Consistency
from symbolon.reading.universe_folder import UniverseFolder


@dataclass(frozen=True, slots=True)
class DeclarationReader:
    schemas: JsonSchemas = field(default_factory=JsonSchemas.bundled)

    def read(self, folders: Sequence[Path]) -> Declaration:
        declarations = (UniverseFolder(folder, self.schemas).read() for folder in folders)
        declaration = reduce(Declaration.union, declarations)
        Consistency(declaration).check()
        return declaration
