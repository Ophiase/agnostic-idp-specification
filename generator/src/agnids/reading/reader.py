from collections.abc import Sequence
from dataclasses import dataclass, field
from functools import reduce
from pathlib import Path

from agnids.model import Declaration
from agnids.reading.conformance import JsonSchemas
from agnids.reading.consistency import Consistency
from agnids.reading.universe_folder import UniverseFolder


@dataclass(frozen=True, slots=True)
class DeclarationReader:
    schemas: JsonSchemas = field(default_factory=JsonSchemas.bundled)

    def read(self, folders: Sequence[Path]) -> Declaration:
        declarations = (UniverseFolder(folder, self.schemas).read() for folder in folders)
        declaration = reduce(Declaration.union, declarations)
        Consistency(declaration).check()
        return declaration
