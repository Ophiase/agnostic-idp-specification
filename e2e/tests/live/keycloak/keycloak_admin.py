import json
from typing import Self

import httpx2

from agnids.json_value import JsonObject
from live.dev_user import DevUser


class KeycloakAdmin:
    """The admin REST API of one realm, signed in as the bootstrap admin."""

    def __init__(self, http: httpx2.Client) -> None:
        self._http = http

    @classmethod
    def signed_in(cls, server: str, realm: str, username: str, password: str) -> Self:
        token = (
            httpx2
            .post(
                f"{server}/realms/master/protocol/openid-connect/token",
                data={
                    "grant_type": "password",
                    "client_id": "admin-cli",
                    "username": username,
                    "password": password,
                },
            )
            .raise_for_status()
            .json()["access_token"]
        )
        return cls(
            httpx2.Client(
                base_url=f"{server}/admin/realms/{realm}",
                headers={"Authorization": f"Bearer {token}"},
            )
        )

    def close(self) -> None:
        self._http.close()

    def secret(self, client_id: str) -> str:
        path = f"clients/{self._client(client_id)['id']}/client-secret"
        return self._http.get(path).raise_for_status().json()["value"]

    def trust_key(self, client_id: str, jwks: JsonObject) -> None:
        client = self._client(client_id)
        attributes = {
            **client["attributes"],
            "use.jwks.string": "true",
            "jwks.string": json.dumps(jwks),
            "token.endpoint.auth.signing.alg": "RS256",
        }
        update = {**client, "attributes": attributes}
        self._http.put(f"clients/{client['id']}", json=update).raise_for_status()

    def seed(self, user: DevUser) -> None:
        self._http.post("users", json=self._representation(user))
        user_id = self._http.get("users", params={"username": user.username, "exact": "true"})
        audience_id = self._client(user.audience)["id"]
        role = self._http.get(f"clients/{audience_id}/roles/{user.role}").raise_for_status()
        self._http.post(
            f"users/{user_id.raise_for_status().json()[0]['id']}/role-mappings/clients/{audience_id}",
            json=[role.json()],
        ).raise_for_status()

    def _client(self, client_id: str) -> dict:
        found = self._http.get("clients", params={"clientId": client_id}).raise_for_status()
        return found.json()[0]

    @staticmethod
    def _representation(user: DevUser) -> JsonObject:
        return {
            "username": user.username,
            "enabled": True,
            "emailVerified": True,
            "email": f"{user.username}@example.org",
            "firstName": user.role,
            "lastName": user.audience,
            "attributes": user.attributes,
            "credentials": [{"type": "password", "value": user.password, "temporary": False}],
        }
