from dataclasses import dataclass
from typing import ClassVar

from agnids.json_value import JsonValue
from agnids.model import Audience, Client, Declaration
from agnids.targets.providers.provider import Provider
from agnids.targets.providers.terraform.terraform_config import TerraformConfig
from agnids.targets.rendered_file import RenderedFile


@dataclass(frozen=True, slots=True)
class CognitoUserPool(Provider):
    """Amazon Cognito through Terraform: a resource server per audience, its roles as scopes."""

    name: ClassVar[str] = "cognito"
    summary: ClassVar[str] = "Terraform for an Amazon Cognito user pool"
    experimental: ClassVar[bool] = True

    def render(self, declaration: Declaration) -> tuple[RenderedFile, ...]:
        config = TerraformConfig("aws", "hashicorp/aws", "~> 6.0")
        pool = config.resource(
            "aws_cognito_user_pool", declaration.name, {"name": declaration.name}
        )
        config.resource(
            "aws_cognito_user_pool_domain",
            declaration.name,
            {
                "domain": config.variable(
                    "cognito_domain_prefix", "The hosted domain's prefix, unique in the region"
                ),
                "user_pool_id": config.of(pool, "id"),
            },
        )
        servers = [self._api(config, pool, audience) for audience in declaration.audiences]
        for client in declaration.clients:
            self._client(config, pool, servers, client)
        return (RenderedFile.json("main.tf.json", config.document()),)

    @staticmethod
    def _api(config: TerraformConfig, pool: str, audience: Audience) -> str:
        server = config.resource(
            "aws_cognito_resource_server",
            audience.name,
            {
                "identifier": audience.name,
                "name": audience.name,
                "user_pool_id": config.of(pool, "id"),
                "scope": [
                    {"scope_name": role.name, "scope_description": role.can}
                    for role in audience.roles
                ],
            },
        )
        for role in audience.roles:
            config.resource(
                "aws_cognito_user_group",
                f"{audience.name}-{role.name}",
                {
                    "name": f"{audience.name}:{role.name}",
                    "description": role.can,
                    "user_pool_id": config.of(pool, "id"),
                },
            )
        return server

    @staticmethod
    def _client(config: TerraformConfig, pool: str, servers: list[str], client: Client) -> None:
        if client.acts_for_users:
            flows, scopes = ["code"], ["openid"]
        else:
            flows = ["client_credentials"]
            scopes = [f"{grant.audience}/{role}" for grant in client.grants for role in grant.roles]
        body: dict[str, JsonValue] = {
            "name": client.client_id,
            "user_pool_id": config.of(pool, "id"),
            "generate_secret": not client.is_public,
            "allowed_oauth_flows_user_pool_client": True,
            "allowed_oauth_flows": list(flows),
            "allowed_oauth_scopes": list(scopes),
            "depends_on": list(servers),
        }
        if client.acts_for_users:
            body["supported_identity_providers"] = ["COGNITO"]
            body["callback_urls"] = list(client.redirect_uris)
            body["logout_urls"] = list(client.post_logout_redirect_uris)
        application = config.resource("aws_cognito_user_pool_client", client.client_id, body)
        config.output(
            f"{client.client_id}-client-id",
            config.of(application, "id"),
            f"The client_id Cognito gave {client.client_id}",
        )
