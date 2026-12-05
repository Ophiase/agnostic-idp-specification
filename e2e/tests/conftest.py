from collections.abc import Mapping
from functools import cache

import pytest
from audience_schema import AudienceSchema
from live import E2ESettings, IssuedToken, LiveProvider
from live.providers import KeycloakLive, MockOAuth2Live, OpenIddictLive

from agnids.model.names import AudienceName
from agnids.reading import DeclarationReader

PROVIDERS: Mapping[str, type[LiveProvider]] = {
    provider.name: provider for provider in (KeycloakLive, MockOAuth2Live, OpenIddictLive)
}


@cache
def live_provider() -> LiveProvider:
    settings = E2ESettings.from_environment()
    declaration = DeclarationReader().read((settings.identity,))
    provider = PROVIDERS[settings.provider](declaration, settings.server)
    provider.wait_until_ready()
    return provider


@cache
def issued_tokens() -> tuple[IssuedToken, ...]:
    return live_provider().tokens()


def pytest_generate_tests(metafunc: pytest.Metafunc) -> None:
    if "token" in metafunc.fixturenames:
        tokens = issued_tokens()
        metafunc.parametrize("token", tokens, ids=[token.label for token in tokens])


@pytest.fixture(scope="session")
def provider() -> LiveProvider:
    return live_provider()


@pytest.fixture(scope="session")
def tokens() -> tuple[IssuedToken, ...]:
    return issued_tokens()


@pytest.fixture(scope="session")
def schemas(provider: LiveProvider) -> Mapping[AudienceName, AudienceSchema]:
    return AudienceSchema.per_audience(provider.declaration)
