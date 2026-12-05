from collections.abc import Mapping

import jwt
import pytest
from audience_schema import AudienceSchema
from live import IssuedToken, LiveProvider

from agnids.model.names import AudienceName

USERS_ONLY = "the declaration cannot yet say a claim is held by users only"


def test_signed(token: IssuedToken, provider: LiveProvider) -> None:
    key = jwt.PyJWKClient(provider.jwks_url(token.audience)).get_signing_key_from_jwt(token.raw)
    jwt.decode(
        token.raw,
        key.key,
        algorithms=["RS256"],
        audience=token.audience,
        issuer=provider.issuer(token.audience),
    )


def test_conforms(token: IssuedToken, schemas: Mapping[AudienceName, AudienceSchema]) -> None:
    schema = schemas[token.audience]
    errors = schema.errors(token.claims)
    if errors and token.for_machine and not schema.errors_but_read_claims(token.claims):
        pytest.xfail(USERS_ONLY)
    assert not errors


def test_roles(token: IssuedToken) -> None:
    assert set(token.granted) <= token.roles
