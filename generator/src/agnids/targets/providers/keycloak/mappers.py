from agnids.json_value import JsonObject
from agnids.model import Claim, ClaimType

OIDC = "openid-connect"
ACCESS_TOKEN_ONLY = {
    "access.token.claim": "true",
    "id.token.claim": "false",
    "userinfo.token.claim": "false",
    "introspection.token.claim": "true",
}


class KeycloakMappers:
    """The mappers that make Keycloak emit the standard token as is."""

    @staticmethod
    def audience(audience: str) -> JsonObject:
        return {
            "name": "aud",
            "protocol": OIDC,
            "protocolMapper": "oidc-audience-mapper",
            "config": {"included.client.audience": audience, **ACCESS_TOKEN_ONLY},
        }

    @staticmethod
    def subject() -> JsonObject:
        return {
            "name": "sub",
            "protocol": OIDC,
            "protocolMapper": "oidc-sub-mapper",
            "config": {"access.token.claim": "true", "introspection.token.claim": "true"},
        }

    @staticmethod
    def roles(audience: str) -> JsonObject:
        return {
            "name": "roles",
            "protocol": OIDC,
            "protocolMapper": "oidc-usermodel-client-role-mapper",
            "config": {
                "usermodel.clientRoleMapping.clientId": audience,
                "claim.name": "roles",
                "multivalued": "true",
                "jsonType.label": "String",
                **ACCESS_TOKEN_ONLY,
            },
        }

    @staticmethod
    def claim(claim: Claim) -> JsonObject:
        json_type = {ClaimType.INTEGER: "long", ClaimType.BOOLEAN: "boolean"}
        return {
            "name": claim.name,
            "protocol": OIDC,
            "protocolMapper": "oidc-usermodel-attribute-mapper",
            "config": {
                "user.attribute": claim.name,
                "claim.name": claim.name,
                "jsonType.label": json_type.get(claim.type, "String"),
                "multivalued": str(claim.type is ClaimType.STRING_LIST).lower(),
                **ACCESS_TOKEN_ONLY,
            },
        }

    @staticmethod
    def client_id(client_id: str) -> JsonObject:
        return {
            "name": "client_id",
            "protocol": OIDC,
            "protocolMapper": "oidc-hardcoded-claim-mapper",
            "config": {
                "claim.name": "client_id",
                "claim.value": client_id,
                "jsonType.label": "String",
                **ACCESS_TOKEN_ONLY,
            },
        }
