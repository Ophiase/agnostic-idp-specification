from dataclasses import dataclass
from typing import ClassVar
from uuid import NAMESPACE_URL, uuid5

from agnids.json_value import JsonObject, JsonValue
from agnids.model import Audience, Client, Declaration
from agnids.targets.providers.provider import Provider
from agnids.targets.providers.terraform.terraform_config import TerraformConfig
from agnids.targets.rendered_file import RenderedFile

USER_ACCESS = "access"
APPLICATION_URI_SCHEME = "api://"  # hardcoded-url: Entra application ID scheme


@dataclass(frozen=True, slots=True)
class EntraId(Provider):
    """Microsoft Entra ID through Terraform: an application per audience, its roles as app roles."""

    name: ClassVar[str] = "entra-id"
    summary: ClassVar[str] = "Terraform for Microsoft Entra ID"
    experimental: ClassVar[bool] = True

    def render(self, declaration: Declaration) -> tuple[RenderedFile, ...]:
        config = TerraformConfig("azuread", "hashicorp/azuread", "~> 3.0")
        for audience in declaration.audiences:
            self._api(config, declaration, audience)
        for client in declaration.clients:
            self._client(config, declaration, client)
        return (RenderedFile.json("main.tf.json", config.document()),)

    @staticmethod
    def stable_id(declaration: Declaration, *path: str) -> str:
        """An id Entra requires to be a UUID, derived from names so a re-render keeps it."""
        return str(uuid5(NAMESPACE_URL, ":".join(("urn:agnids", declaration.name, *path))))

    def _api(self, config: TerraformConfig, declaration: Declaration, audience: Audience) -> None:
        app_roles: list[JsonValue] = [
            {
                "allowed_member_types": ["User", "Application"],
                "description": role.can,
                "display_name": role.name,
                "enabled": True,
                "id": self.stable_id(declaration, audience.name, role.name),
                "value": role.name,
            }
            for role in audience.roles
        ]
        access: JsonObject = {
            "admin_consent_description": f"Call {audience.name} as the signed-in user",
            "admin_consent_display_name": f"Access {audience.name}",
            "enabled": True,
            "id": self.stable_id(declaration, audience.name, USER_ACCESS),
            "type": "User",
            "value": USER_ACCESS,
        }
        application = config.resource(
            "azuread_application",
            f"api-{audience.name}",
            {
                "display_name": audience.name,
                "description": audience.summary,
                "identifier_uris": [f"{APPLICATION_URI_SCHEME}{audience.name}"],
                "api": {"requested_access_token_version": 2, "oauth2_permission_scope": [access]},
                "app_role": app_roles,
            },
        )
        config.resource(
            "azuread_service_principal",
            f"api-{audience.name}",
            {"client_id": config.of(application, "client_id")},
        )

    def _client(self, config: TerraformConfig, declaration: Declaration, client: Client) -> None:
        body: dict[str, JsonValue] = {"display_name": client.client_name}
        if client.acts_for_users:
            uris: JsonObject = {"redirect_uris": list(client.redirect_uris)}
            body["single_page_application" if client.is_public else "web"] = uris
            body["required_resource_access"] = [
                {
                    "resource_app_id": config.of(
                        config.address("azuread_application", f"api-{audience}"), "client_id"
                    ),
                    "resource_access": [
                        {
                            "id": self.stable_id(declaration, audience, USER_ACCESS),
                            "type": "Scope",
                        }
                    ],
                }
                for audience in client.audiences
            ]
        application = config.resource("azuread_application", f"client-{client.client_id}", body)
        config.output(
            f"{client.client_id}-client-id",
            config.of(application, "client_id"),
            f"The client_id Entra gave {client.client_id}",
        )
        principal = config.resource(
            "azuread_service_principal",
            f"client-{client.client_id}",
            {"client_id": config.of(application, "client_id")},
        )
        if not client.acts_for_itself:
            return
        for grant in client.grants:
            for role in grant.roles:
                config.resource(
                    "azuread_app_role_assignment",
                    f"{client.client_id}-{grant.audience}-{role}",
                    {
                        "app_role_id": self.stable_id(declaration, grant.audience, role),
                        "principal_object_id": config.of(principal, "object_id"),
                        "resource_object_id": config.of(
                            config.address("azuread_service_principal", f"api-{grant.audience}"),
                            "object_id",
                        ),
                    },
                )
