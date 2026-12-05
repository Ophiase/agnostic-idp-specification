from symbolon.json_value import JsonObject, JsonValue
from symbolon.model import AuthMethod, Client, GrantType
from symbolon.targets.providers.keycloak.mappers import OIDC, KeycloakMappers

AUTHENTICATORS = {
    AuthMethod.CLIENT_SECRET_BASIC: "client-secret",
    AuthMethod.CLIENT_SECRET_POST: "client-secret",
    AuthMethod.PRIVATE_KEY_JWT: "client-jwt",
    AuthMethod.TLS_CLIENT_AUTH: "client-x509",
}


class KeycloakClient:
    """A client as Keycloak's realm import reads it."""

    @staticmethod
    def resource_server(audience: str, summary: str) -> JsonObject:
        return {
            "clientId": audience,
            "name": summary,
            "protocol": OIDC,
            "enabled": True,
            "bearerOnly": True,
            "standardFlowEnabled": False,
            "directAccessGrantsEnabled": False,
        }

    @classmethod
    def of(cls, client: Client) -> JsonObject:
        document: dict[str, JsonValue] = {
            "clientId": client.client_id,
            "name": client.client_name,
            "protocol": OIDC,
            "enabled": True,
            "publicClient": client.is_public,
            "standardFlowEnabled": client.acts_for_users,
            "serviceAccountsEnabled": client.acts_for_itself,
            "implicitFlowEnabled": False,
            "directAccessGrantsEnabled": False,
            "redirectUris": list(client.redirect_uris),
            "attributes": cls._attributes(client),
            "defaultClientScopes": ["basic"],
            "optionalClientScopes": list(client.audiences),
            "protocolMappers": [KeycloakMappers.client_id(client.client_id)],
        }
        if not client.is_public:
            document["clientAuthenticatorType"] = AUTHENTICATORS[client.auth_method]
        return document

    @staticmethod
    def _attributes(client: Client) -> dict[str, str]:
        attributes = {
            "post.logout.redirect.uris": "##".join(client.post_logout_redirect_uris),
            "oauth2.device.authorization.grant.enabled": str(
                client.allows(GrantType.DEVICE_CODE)
            ).lower(),
            "standard.token.exchange.enabled": str(client.allows(GrantType.TOKEN_EXCHANGE)).lower(),
            "use.refresh.tokens": str(client.allows(GrantType.REFRESH_TOKEN)).lower(),
        }
        if client.acts_for_users:
            attributes["pkce.code.challenge.method"] = "S256"
        return attributes

    @staticmethod
    def service_account(client: Client) -> JsonObject:
        return {
            "username": f"service-account-{client.client_id}",
            "enabled": True,
            "serviceAccountClientId": client.client_id,
            "clientRoles": {str(grant.audience): list(grant.roles) for grant in client.grants},
        }
