from dataclasses import dataclass
from typing import ClassVar

from agnids.json_value import JsonValue
from agnids.model import Audience, AuthMethod, Client, Declaration, GrantType
from agnids.targets.providers.provider import Provider
from agnids.targets.providers.terraform.terraform_config import TerraformConfig
from agnids.targets.rendered_file import RenderedFile

GRANT_TYPES = {
    GrantType.AUTHORIZATION_CODE: "authorization_code",
    GrantType.REFRESH_TOKEN: "refresh_token",
    GrantType.CLIENT_CREDENTIALS: "client_credentials",
    GrantType.DEVICE_CODE: "urn:ietf:params:oauth:grant-type:device_code",
}
AUTHENTICATION_METHODS = {
    AuthMethod.NONE: "none",
    AuthMethod.CLIENT_SECRET_BASIC: "client_secret_basic",
    AuthMethod.CLIENT_SECRET_POST: "client_secret_post",
}


@dataclass(frozen=True, slots=True)
class Auth0Tenant(Provider):
    """Auth0 through Terraform: an API per audience, its roles as permissions of Auth0 roles."""

    name: ClassVar[str] = "auth0"
    summary: ClassVar[str] = "Terraform for an Auth0 tenant"
    experimental: ClassVar[bool] = True

    def render(self, declaration: Declaration) -> tuple[RenderedFile, ...]:
        config = TerraformConfig("auth0", "auth0/auth0", "~> 1.0")
        for audience in declaration.audiences:
            self._api(config, audience)
        for client in declaration.clients:
            self._client(config, client)
        return (RenderedFile.json("main.tf.json", config.document()),)

    def _api(self, config: TerraformConfig, audience: Audience) -> None:
        api = config.resource(
            "auth0_resource_server",
            audience.name,
            {
                "name": audience.name,
                "identifier": audience.name,
                "token_dialect": "rfc9068_profile_authz",
                "enforce_policies": True,
                "skip_consent_for_verifiable_first_party_clients": True,
            },
        )
        config.resource(
            "auth0_resource_server_scopes",
            audience.name,
            {
                "resource_server_identifier": config.of(api, "identifier"),
                "scopes": [{"name": role.name, "description": role.can} for role in audience.roles],
            },
        )
        for role in audience.roles:
            label = f"{audience.name}-{role.name}"
            auth0_role = config.resource(
                "auth0_role",
                label,
                {"name": f"{audience.name}:{role.name}", "description": role.can},
            )
            config.resource(
                "auth0_role_permissions",
                label,
                {
                    "role_id": config.of(auth0_role, "id"),
                    "permissions": [
                        {
                            "name": implied,
                            "resource_server_identifier": config.of(api, "identifier"),
                        }
                        for implied in audience.implied(role.name)
                    ],
                },
            )

    def _client(self, config: TerraformConfig, client: Client) -> None:
        application = config.resource(
            "auth0_client",
            client.client_id,
            {
                "name": client.client_name,
                "description": f"Declared as {client.client_id}",
                "app_type": self._app_type(client),
                "oidc_conformant": True,
                "grant_types": [
                    GRANT_TYPES[grant] for grant in client.grant_types if grant in GRANT_TYPES
                ],
                "callbacks": list(client.redirect_uris),
                "allowed_logout_urls": list(client.post_logout_redirect_uris),
            },
        )
        config.output(
            f"{client.client_id}-client-id",
            config.of(application, "client_id"),
            f"The client_id Auth0 gave {client.client_id}",
        )
        if client.auth_method in AUTHENTICATION_METHODS:
            config.resource(
                "auth0_client_credentials",
                client.client_id,
                {
                    "client_id": config.of(application, "client_id"),
                    "authentication_method": AUTHENTICATION_METHODS[client.auth_method],
                },
            )
        if not client.acts_for_itself:
            return
        for grant in client.grants:
            scopes: list[JsonValue] = list(grant.roles)
            config.resource(
                "auth0_client_grant",
                f"{client.client_id}-{grant.audience}",
                {
                    "client_id": config.of(application, "client_id"),
                    "audience": grant.audience,
                    "scopes": scopes,
                    "depends_on": [config.address("auth0_resource_server_scopes", grant.audience)],
                },
            )

    @staticmethod
    def _app_type(client: Client) -> str:
        if not client.acts_for_users:
            return "non_interactive"
        return "spa" if client.is_public else "regular_web"
