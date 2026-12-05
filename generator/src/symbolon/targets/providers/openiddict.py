from dataclasses import dataclass
from typing import ClassVar

from symbolon.json_value import JsonObject
from symbolon.model import Audience, Client, Declaration, GrantType
from symbolon.targets.rendered_file import RenderedFile
from symbolon.targets.target import Target

ENDPOINTS = {
    GrantType.AUTHORIZATION_CODE: ("ept:authorization", "ept:end_session", "rst:code"),
    GrantType.DEVICE_CODE: ("ept:device_authorization",),
}


@dataclass(frozen=True, slots=True)
class OpenIddictSeed(Target):
    """Descriptors for OpenIddict's application and scope managers, and the roles to issue."""

    name: ClassVar[str] = "openiddict"
    summary: ClassVar[str] = "An OpenIddict seed: application and scope descriptors, client roles"

    def render(self, declaration: Declaration) -> tuple[RenderedFile, ...]:
        return (
            RenderedFile.json(
                "openiddict/seed.json",
                {
                    "Scopes": [self._scope(audience) for audience in declaration.audiences],
                    "Applications": [self._application(client) for client in declaration.clients],
                    "ClientRoles": {
                        client.client_id: {
                            str(grant.audience): list(grant.roles) for grant in client.grants
                        }
                        for client in declaration.clients
                        if client.acts_for_itself
                    },
                    "DefaultUserRoles": {
                        str(audience.name): [audience.default_role]
                        for audience in declaration.audiences
                        if audience.default_role
                    },
                },
            ),
        )

    @staticmethod
    def _scope(audience: Audience) -> JsonObject:
        return {
            "Name": audience.name,
            "DisplayName": audience.summary,
            "Resources": [audience.name],
        }

    @classmethod
    def _application(cls, client: Client) -> JsonObject:
        return {
            "ClientId": client.client_id,
            "DisplayName": client.client_name,
            "ClientType": "public" if client.is_public else "confidential",
            "Permissions": cls._permissions(client),
            "Requirements": ["ft:pkce"] if client.acts_for_users else [],
            "RedirectUris": list(client.redirect_uris),
            "PostLogoutRedirectUris": list(client.post_logout_redirect_uris),
        }

    @staticmethod
    def _permissions(client: Client) -> list[str]:
        endpoints = (
            endpoint
            for grant_type in client.grant_types
            for endpoint in ENDPOINTS.get(grant_type, ())
        )
        return [
            "ept:token",
            *endpoints,
            *(f"gt:{grant_type}" for grant_type in client.grant_types),
            *(f"scp:{audience}" for audience in client.audiences),
        ]
