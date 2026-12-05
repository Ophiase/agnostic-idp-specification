from typing import ClassVar, override

import httpx2

from agnids.model import Client
from agnids.model.client.grant import Grant
from agnids.model.names import AudienceName
from live.issued_token import IssuedToken
from live.live_provider import LiveProvider


class MockOAuth2Live(LiveProvider):
    """mock-oauth2-server: one issuer per audience, a mapping per client, any secret accepted."""

    name: ClassVar[str] = "mock-oauth2"

    @override
    def issuer(self, audience: AudienceName) -> str:
        return f"{self.server}/{audience}"

    @override
    def jwks_url(self, audience: AudienceName) -> str:
        return f"{self.issuer(audience)}/jwks"

    @override
    def tokens(self) -> tuple[IssuedToken, ...]:
        return tuple(
            self._token(client, grant)
            for client in self.declaration.clients
            for grant in client.grants
        )

    def _token(self, client: Client, grant: Grant) -> IssuedToken:
        response = httpx2.post(
            f"{self.issuer(grant.audience)}/token",
            data={
                "grant_type": "client_credentials",
                "client_id": client.client_id,
                "client_secret": "unchecked",
            },
        ).raise_for_status()
        return IssuedToken(
            audience=grant.audience,
            client_id=client.client_id,
            user=None if client.acts_for_itself else f"user-of-{client.client_id}",
            granted=grant.roles,
            raw=response.json()["access_token"],
        )
