import json
from dataclasses import dataclass
from importlib.resources import files
from pathlib import Path
from typing import Self

from jsonschema import Draft202012Validator

from symbolon.json_value import JsonObject, JsonValue
from symbolon.reading.conformance.kind import Kind
from symbolon.reading.declaration_error import DeclarationError


@dataclass(frozen=True, slots=True)
class JsonSchemas:
    """The standard's schemas, as bundled with the package."""

    documents: dict[Kind, JsonObject]

    @classmethod
    def bundled(cls) -> Self:
        folder = files("symbolon") / "schemas"
        return cls({
            kind: json.loads((folder / f"{kind}.schema.json").read_text()) for kind in Kind
        })

    def document(self, kind: Kind) -> JsonObject:
        return self.documents[kind]

    def validate(self, kind: Kind, document: JsonValue, origin: Path) -> None:
        validator = Draft202012Validator(self.documents[kind])
        problems = tuple(
            f"{origin}: {'/'.join(map(str, error.absolute_path)) or '(root)'}: {error.message}"
            for error in validator.iter_errors(document)
        )
        if problems:
            raise DeclarationError(problems)
