from dataclasses import dataclass, field
from pathlib import PurePosixPath
from typing import ClassVar

from agnids.json_value import JsonObject, JsonValue
from agnids.model import Audience, Claim, ClaimType, Declaration
from agnids.reading import JsonSchemas, Kind
from agnids.targets.rendered_file import RenderedFile
from agnids.targets.target import Target

BASE = "access-token"
CLAIM_SCHEMAS: dict[ClaimType, JsonObject] = {
    ClaimType.STRING: {"type": "string"},
    ClaimType.INTEGER: {"type": "integer"},
    ClaimType.BOOLEAN: {"type": "boolean"},
    ClaimType.STRING_LIST: {"type": "array", "items": {"type": "string"}},
}


@dataclass(frozen=True, slots=True)
class TokenSchema(Target):
    """The standard's access token, narrowed to one audience: its aud, its roles, its claims."""

    name: ClassVar[str] = "schema"
    summary: ClassVar[str] = "One JSON Schema per audience: the token a conformant provider issues"
    schemas: JsonSchemas = field(default_factory=JsonSchemas.bundled)

    @property
    def folder(self) -> PurePosixPath:
        return PurePosixPath("schemas")

    def render(self, declaration: Declaration) -> tuple[RenderedFile, ...]:
        return tuple(
            RenderedFile.json(
                f"{audience.name}.access-token.schema.json",
                self._narrowed(audience, declaration),
            )
            for audience in declaration.audiences
        )

    def _narrowed(self, audience: Audience, declaration: Declaration) -> JsonObject:
        claims = tuple(declaration.claim(name) for name in audience.reads)
        properties: dict[str, JsonValue] = {
            "aud": {"oneOf": [{"const": audience.name}, {"const": [audience.name]}]},
            "roles": {"items": {"enum": list(audience.role_names)}},
        }
        properties |= {str(claim.name): self._claim(claim) for claim in claims}
        base = self.schemas.document(Kind.ACCESS_TOKEN)
        return {
            "$schema": base["$schema"],
            "$id": f"urn:agnids:0.1:access-token:{audience.name}",
            "title": f"Access token for {audience.name}",
            "allOf": [{"$ref": f"#/$defs/{BASE}"}],
            "required": [claim.name for claim in claims],
            "properties": properties,
            "$defs": {BASE: base},
        }

    @staticmethod
    def _claim(claim: Claim) -> JsonObject:
        schema: dict[str, JsonValue] = {"description": claim.summary, **CLAIM_SCHEMAS[claim.type]}
        if claim.format:
            schema["format"] = claim.format.value
        return schema
