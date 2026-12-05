from collections.abc import Sequence
from dataclasses import dataclass
from typing import ClassVar

from agnids.json_value import JsonObject
from agnids.model import Audience, Claim, Declaration
from agnids.targets.providers.keycloak.keycloak_client import KeycloakClient
from agnids.targets.providers.keycloak.mappers import OIDC, KeycloakMappers
from agnids.targets.providers.keycloak.user_profile import KeycloakUserProfile
from agnids.targets.providers.provider import Provider
from agnids.targets.rendered_file import RenderedFile


@dataclass(frozen=True, slots=True)
class KeycloakRealm(Provider):
    """A realm for kc.sh import: one bearer-only client and one client scope per audience."""

    name: ClassVar[str] = "keycloak"
    summary: ClassVar[str] = "A Keycloak realm import that emits the standard token"

    def render(self, declaration: Declaration) -> tuple[RenderedFile, ...]:
        return (RenderedFile.json("realm.json", self._realm(declaration)),)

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
                self._basic_scope(),
                *(self._scope(audience, declaration) for audience in declaration.audiences),
            ],
            "components": {
                "org.keycloak.userprofile.UserProfileProvider": [
                    KeycloakUserProfile.component(self._read_claims(declaration))
                ]
            },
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
    def _basic_scope() -> JsonObject:
        return {
            "name": "basic",
            "description": "The subject of every token",
            "protocol": OIDC,
            "attributes": {
                "include.in.token.scope": "false",
                "display.on.consent.screen": "false",
            },
            "protocolMappers": [KeycloakMappers.subject()],
        }

    @staticmethod
    def _read_claims(declaration: Declaration) -> tuple[Claim, ...]:
        read = {name for audience in declaration.audiences for name in audience.reads}
        return tuple(claim for claim in declaration.claims if claim.name in read)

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
