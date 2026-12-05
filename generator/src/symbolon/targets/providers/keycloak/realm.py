from collections.abc import Sequence
from dataclasses import dataclass
from typing import ClassVar

from symbolon.json_value import JsonObject
from symbolon.model import Audience, Declaration
from symbolon.targets.providers.keycloak.keycloak_client import KeycloakClient
from symbolon.targets.providers.keycloak.mappers import OIDC, KeycloakMappers
from symbolon.targets.rendered_file import RenderedFile
from symbolon.targets.target import Target


@dataclass(frozen=True, slots=True)
class KeycloakRealm(Target):
    """A realm for kc.sh import: one bearer-only client and one client scope per audience."""

    name: ClassVar[str] = "keycloak"
    summary: ClassVar[str] = "A Keycloak realm import that emits the standard token"

    def render(self, declaration: Declaration) -> tuple[RenderedFile, ...]:
        return (RenderedFile.json("keycloak/realm.json", self._realm(declaration)),)

    def _realm(self, declaration: Declaration) -> JsonObject:
        default_roles = f"default-roles-{declaration.name}"
        return {
            "realm": declaration.name,
            "enabled": True,
            "sslRequired": "external",
            "clients": [
                *(
                    KeycloakClient.resource_server(audience.name, audience.summary)
                    for audience in declaration.audiences
                ),
                *(KeycloakClient.of(client) for client in declaration.clients),
            ],
            "clientScopes": [
                self._scope(audience, declaration) for audience in declaration.audiences
            ],
            "roles": {
                "realm": [self._default_role(default_roles, declaration)],
                "client": {
                    str(audience.name): self._roles(audience) for audience in declaration.audiences
                },
            },
            "defaultRole": {"name": default_roles, "composite": True, "clientRole": False},
            "users": [
                KeycloakClient.service_account(client)
                for client in declaration.clients
                if client.acts_for_itself
            ],
        }

    @staticmethod
    def _scope(audience: Audience, declaration: Declaration) -> JsonObject:
        return {
            "name": audience.name,
            "description": audience.summary,
            "protocol": OIDC,
            "attributes": {
                "include.in.token.scope": "true",
                "display.on.consent.screen": "false",
            },
            "protocolMappers": [
                KeycloakMappers.audience(audience.name),
                KeycloakMappers.roles(audience.name),
                *(KeycloakMappers.claim(declaration.claim(name)) for name in audience.reads),
            ],
        }

    @staticmethod
    def _roles(audience: Audience) -> Sequence[JsonObject]:
        return [
            {
                "name": role.name,
                "description": role.can,
                "clientRole": True,
                "composite": bool(role.includes),
                **(
                    {"composites": {"client": {str(audience.name): list(role.includes)}}}
                    if role.includes
                    else {}
                ),
            }
            for role in audience.roles
        ]

    @staticmethod
    def _default_role(name: str, declaration: Declaration) -> JsonObject:
        defaults: JsonObject = {
            str(audience.name): [audience.default_role]
            for audience in declaration.audiences
            if audience.default_role
        }
        return {
            "name": name,
            "description": "Granted to every new user",
            "composite": True,
            "composites": {"client": defaults},
        }
