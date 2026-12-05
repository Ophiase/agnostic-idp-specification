import html
import re
from urllib.parse import parse_qs, urlsplit

import httpx2

from agnids.model import Client
from agnids.model.names import AudienceName
from live.dev_user import DevUser
from live.providers.pkce import Pkce

LOGIN_FORM = re.compile(r'id="kc-form-login"[^>]*action="([^"]+)"')


class KeycloakLogin:
    """Signs a user in to a client through Keycloak's login form: the code flow with PKCE."""

    def __init__(self, oidc: str, client: Client) -> None:
        self._oidc = oidc
        self._client = client
        self._pkce = Pkce.generated()

    def token(self, user: DevUser, audience: AudienceName) -> str:
        exchange = httpx2.post(
            f"{self._oidc}/token",
            data={
                "grant_type": "authorization_code",
                "client_id": self._client.client_id,
                "code": self._code(user, audience),
                "redirect_uri": self._callback,
                "code_verifier": self._pkce.verifier,
            },
        )
        return exchange.raise_for_status().json()["access_token"]

    def _code(self, user: DevUser, audience: AudienceName) -> str:
        page = self._login_page(audience)
        redirect = httpx2.post(
            self._form_action(page),
            data={"username": user.username, "password": user.password},
            headers=self._secure_cookies_resent_over_http(page),
        )
        return parse_qs(urlsplit(redirect.headers["location"]).query)["code"][0]

    @staticmethod
    def _secure_cookies_resent_over_http(page: httpx2.Response) -> dict[str, str]:
        return {"Cookie": "; ".join(f"{name}={value}" for name, value in page.cookies.items())}

    def _login_page(self, audience: AudienceName) -> httpx2.Response:
        return httpx2.get(
            f"{self._oidc}/auth",
            params={
                "client_id": self._client.client_id,
                "response_type": "code",
                "redirect_uri": self._callback,
                "scope": f"openid {audience}",
                **self._pkce.challenge_parameters,
            },
        ).raise_for_status()

    def _form_action(self, page: httpx2.Response) -> str:
        found = LOGIN_FORM.search(page.text)
        if found is None:
            raise LookupError(f"no login form for {self._client.client_id}")
        return html.unescape(found.group(1))

    @property
    def _callback(self) -> str:
        return self._client.redirect_uris[0]
