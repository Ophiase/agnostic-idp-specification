from agnids.json_value import JsonObject, JsonValue
from agnids.targets.identifier import Identifier


class TerraformConfig:
    """A Terraform configuration in JSON syntax, built one resource at a time."""

    def __init__(self, provider: str, source: str, version: str) -> None:
        self._providers: dict[str, JsonValue] = {provider: {"source": source, "version": version}}
        self._variables: dict[str, JsonValue] = {}
        self._resources: dict[str, dict[str, JsonValue]] = {}
        self._outputs: dict[str, JsonValue] = {}

    def variable(self, name: str, description: str) -> str:
        self._variables[name] = {"type": "string", "description": description}
        return f"${{var.{name}}}"

    def resource(self, kind: str, name: str, body: JsonObject) -> str:
        self._resources.setdefault(kind, {})[Identifier(name).snake] = body
        return self.address(kind, name)

    @staticmethod
    def address(kind: str, name: str) -> str:
        return f"{kind}.{Identifier(name).snake}"

    def output(self, name: str, value: str, description: str) -> None:
        self._outputs[Identifier(name).snake] = {"value": value, "description": description}

    @staticmethod
    def of(address: str, attribute: str) -> str:
        return f"${{{address}.{attribute}}}"

    def document(self) -> JsonObject:
        document: dict[str, JsonValue] = {"terraform": {"required_providers": self._providers}}
        if self._variables:
            document["variable"] = self._variables
        document["resource"] = self._resources
        if self._outputs:
            document["output"] = self._outputs
        return document
