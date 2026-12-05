import json
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Self

from jsonschema import Draft202012Validator

from agnids.json_value import JsonObject, JsonValue
from agnids.model import Declaration
from agnids.model.names import AudienceName
from agnids.targets.providers import TokenSchema

SUFFIX = ".access-token.schema.json"


@dataclass(frozen=True, slots=True)
class AudienceSchema:
    """The token schema of one audience, with and without the claims it reads."""

    schema: JsonObject

    @classmethod
    def per_audience(cls, declaration: Declaration) -> Mapping[AudienceName, Self]:
        return {
            AudienceName(file.path.name.removesuffix(SUFFIX)): cls(json.loads(file.content))
            for file in TokenSchema().render(declaration)
        }

    def errors(self, claims: Mapping[str, JsonValue]) -> tuple[str, ...]:
        return self._errors(self.schema, claims)

    def errors_but_read_claims(self, claims: Mapping[str, JsonValue]) -> tuple[str, ...]:
        without = {key: value for key, value in self.schema.items() if key != "required"}
        return self._errors(without, claims)

    @staticmethod
    def _errors(schema: JsonObject, claims: Mapping[str, JsonValue]) -> tuple[str, ...]:
        validator = Draft202012Validator(schema, format_checker=Draft202012Validator.FORMAT_CHECKER)
        return tuple(error.message for error in validator.iter_errors(claims))
