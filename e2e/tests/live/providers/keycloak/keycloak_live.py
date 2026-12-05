import os
from contextlib import closing
from typing import ClassVar, override

import httpx2

from agnids.model import AuthMethod, Client
from agnids.model.client.grant import Grant
from agnids.model.names import AudienceName
from live.dev_user import DevUser
from live.issued_token import IssuedToken
from live.live_provider import LiveProvider
from live.providers.keycloak.client_assertion import ClientAssertion
from live.providers.keycloak.keycloak_admin import KeycloakAdmin
from live.providers.keycloak.keycloak_login import KeycloakLogin

ASSERTION_TYPE = "urn:ietf:params:oauth:client-assertion-type:jwt-bearer"


class KeycloakLive(LiveProvider):
    """Keycloak with the rendered realm imported: users seeded, credentials read back."""

    name: ClassVar[str] = "keycloak"

    @property
    def realm(self) -> str:
        return f"{self.server}/realms/{self.declaration.name}"

    @property
    def oidc(self) -> str:
        return f"{self.realm}/protocol/openid-connect"

    @override
    def issuer(self, audience: AudienceName) -> str:
        return self.realm

    @override
    def jwks_url(self, audience: AudienceName) -> str:
        return f"{self.oidc}/certs"

    @override
    def tokens(self) -> tuple[IssuedToken, ...]:
        users = DevUser.for_declaration(self.declaration)
        with closing(self._admin()) as admin:
            for user in users:
                admin.seed(user)
            machines = tuple(
                self._machine_token(admin, client, grant)
                for client in self.declaration.clients
                if client.acts_for_itself
                for grant in client.grants
            )
        return (*machines, *self._user_tokens(users))

    def _admin(self) -> KeycloakAdmin:
        return KeycloakAdmin.signed_in(
            self.server,
            self.declaration.name,
            os.environ["KC_BOOTSTRAP_ADMIN_USERNAME"],
            os.environ["KC_BOOTSTRAP_ADMIN_PASSWORD"],
        )

    def _user_tokens(self, users: tuple[DevUser, ...]) -> tuple[IssuedToken, ...]:
        return tuple(
            IssuedToken(
                audience=user.audience,
                client_id=client.client_id,
                user=user.username,
                granted=(user.role,),
                raw=KeycloakLogin(self.oidc, client).token(user, user.audience),
            )
            for client in self.declaration.clients
            if client.acts_for_users
            for user in users
            if user.audience in client.audiences
        )

    def _machine_token(self, admin: KeycloakAdmin, client: Client, grant: Grant) -> IssuedToken:
        request = {"grant_type": "client_credentials", "client_id": client.client_id}
        response = httpx2.post(
            f"{self.oidc}/token",
            data={**request, "scope": grant.audience, **self._credentials(admin, client)},
        ).raise_for_status()
        return IssuedToken(
            audience=grant.audience,
            client_id=client.client_id,
            user=None,
            granted=grant.roles,
            raw=response.json()["access_token"],
        )

    def _credentials(self, admin: KeycloakAdmin, client: Client) -> dict[str, str]:
        match client.auth_method:
            case AuthMethod.CLIENT_SECRET_BASIC | AuthMethod.CLIENT_SECRET_POST:
                return {"client_secret": admin.secret(client.client_id)}
            case AuthMethod.PRIVATE_KEY_JWT:
                assertion = ClientAssertion.generated()
                admin.trust_key(client.client_id, assertion.jwks)
                return {
                    "client_assertion_type": ASSERTION_TYPE,
                    "client_assertion": assertion.signed(client.client_id, self.realm),
                }
            case _:
                raise NotImplementedError(f"{client.auth_method} is not exercised end to end")
