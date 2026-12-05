from dataclasses import dataclass
from typing import ClassVar

from symbolon.json_value import JsonObject, JsonValue
from symbolon.model import Audience, ClaimName, Client, Declaration
from symbolon.targets.rendered_file import RenderedFile
from symbolon.targets.target import Target

TOKEN_EXPIRY_SECONDS = 3600


@dataclass(frozen=True, slots=True)
class MockOAuth2(Target):
    """A mock-oauth2-server configuration: one issuer per audience, one mapping per client."""

    name: ClassVar[str] = "mock-oauth2"
    summary: ClassVar[str] = "A mock-oauth2-server JSON_CONFIG for local runs and tests"

    def render(self, declaration: Declaration) -> tuple[RenderedFile, ...]:
        return (
            RenderedFile.json(
                "mock-oauth2/config.json",
                {
                    "interactiveLogin": True,
                    "tokenCallbacks": [
                        self._issuer(audience, declaration) for audience in declaration.audiences
                    ],
                },
            ),
        )

    def _issuer(self, audience: Audience, declaration: Declaration) -> JsonObject:
        examples: JsonObject = {
            str(name): self._example(declaration, name) for name in audience.reads
        }
        callers = tuple(
            client for client in declaration.clients if audience.name in client.audiences
        )
        return {
            "issuerId": audience.name,
            "tokenExpiry": TOKEN_EXPIRY_SECONDS,
            "requestMappings": [
                *(self._mapping(client, audience, examples) for client in callers),
                {
                    "requestParam": "client_id",
                    "match": "*",
                    "claims": {
                        "aud": [audience.name],
                        "roles": [audience.default_role] if audience.default_role else [],
                        **examples,
                    },
                },
            ],
        }

    @staticmethod
    def _mapping(client: Client, audience: Audience, examples: JsonObject) -> JsonObject:
        grant = next(grant for grant in client.grants if grant.audience == audience.name)
        claims: dict[str, JsonValue] = {
            "aud": [audience.name],
            "client_id": client.client_id,
            "roles": list(
                grant.roles or ((audience.default_role,) if audience.default_role else ())
            ),
            **examples,
        }
        if client.acts_for_itself and not client.acts_for_users:
            claims["sub"] = client.client_id
        return {"requestParam": "client_id", "match": client.client_id, "claims": claims}

    @staticmethod
    def _example(declaration: Declaration, name: ClaimName) -> JsonValue:
        example = declaration.claim(name).example
        return list(example) if isinstance(example, tuple) else example
