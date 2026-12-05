import json
import secrets
import time
import uuid
from dataclasses import dataclass
from typing import Self

import jwt
from cryptography.hazmat.primitives.asymmetric import rsa
from jwt.algorithms import RSAAlgorithm

from agnids.json_value import JsonObject


@dataclass(frozen=True, slots=True)
class ClientAssertion:
    """A key pair generated for one run, to authenticate a client by RFC 7523 signed assertions."""

    key: rsa.RSAPrivateKey
    key_id: str

    @classmethod
    def generated(cls) -> Self:
        return cls(
            rsa.generate_private_key(public_exponent=65537, key_size=2048), secrets.token_hex(8)
        )

    @property
    def jwks(self) -> JsonObject:
        public = json.loads(RSAAlgorithm.to_jwk(self.key.public_key()))
        return {"keys": [{**public, "kid": self.key_id, "use": "sig", "alg": "RS256"}]}

    def signed(self, client_id: str, audience: str) -> str:
        now = int(time.time())
        claims = {
            "iss": client_id,
            "sub": client_id,
            "aud": audience,
            "jti": str(uuid.uuid4()),
            "iat": now,
            "exp": now + 60,
        }
        return jwt.encode(claims, self.key, algorithm="RS256", headers={"kid": self.key_id})
