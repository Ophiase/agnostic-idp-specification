import os
from typing import ClassVar, override
from urllib.parse import parse_qs, urlsplit

import httpx2

from agnids.model import Client
from agnids.model.client.grant import Grant
from agnids.model.names import AudienceName
from live.dev_user import DevUser
from live.issued_token import IssuedToken
from live.live_provider import LiveProvider
from live.providers.pkce import Pkce


class OpenIddictLive(LiveProvider):
    """The reference OpenIddict host: the seed imported, users added through its dev endpoint."""

    name: ClassVar[str] = "openiddict"

    @override
    def issuer(self, audience: AudienceName) -> str:
        return f"{self.server}/"

    @override
    def jwks_url(self, audience: AudienceName) -> str:
        return f"{self.server}/.well-known/jwks"

    @override
    def tokens(self) -> tuple[IssuedToken, ...]:
        users = DevUser.for_declaration(self.declaration)
        for user in users:
            httpx2.post(
                f"{self.server}/dev/users", json=self._representation(user)
            ).raise_for_status()
        machines = tuple(
            self._machine_token(client, grant)
            for client in self.declaration.clients
            if client.acts_for_itself
            for grant in client.grants
        )
        humans = tuple(
            self._user_token(client, user)
            for client in self.declaration.clients
            if client.acts_for_users
            for user in users
            if user.audience in client.audiences
        )
        return (*machines, *humans)

    def _machine_token(self, client: Client, grant: Grant) -> IssuedToken:
        response = httpx2.post(
            f"{self.server}/connect/token",
            data={
                "grant_type": "client_credentials",
                "client_id": client.client_id,
                "client_secret": os.environ["OPENIDDICT_CLIENT_SECRET"],
                "scope": grant.audience,
            },
        ).raise_for_status()
        return IssuedToken(
            grant.audience, client.client_id, None, grant.roles, response.json()["access_token"]
        )

    def _user_token(self, client: Client, user: DevUser) -> IssuedToken:
        pkce = Pkce.generated()
        redirect = httpx2.get(
            f"{self.server}/connect/authorize",
            params={
                "client_id": client.client_id,
                "response_type": "code",
                "redirect_uri": client.redirect_uris[0],
                "scope": f"openid {user.audience}",
                "login_hint": user.username,
                **pkce.challenge_parameters,
            },
        )
        code = parse_qs(urlsplit(redirect.headers["location"]).query)["code"][0]
        response = httpx2.post(
            f"{self.server}/connect/token",
            data={
                "grant_type": "authorization_code",
                "client_id": client.client_id,
                "code": code,
                "redirect_uri": client.redirect_uris[0],
                "code_verifier": pkce.verifier,
            },
        ).raise_for_status()
        return IssuedToken(
            user.audience,
            client.client_id,
            user.username,
            (user.role,),
            response.json()["access_token"],
        )

    @staticmethod
    def _representation(user: DevUser) -> dict:
        return {
            "username": user.username,
            "roles": {user.audience: [user.role]},
            "claims": {name: str(value) for name, value in user.claims.items()},
        }
