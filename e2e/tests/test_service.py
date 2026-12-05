import httpx2
import pytest
from live import E2ESettings, IssuedToken
from scenario import Scenario
from test_tokens import USERS_ONLY

from agnids.model.names import AudienceName, RoleName

LOANS = AudienceName("loans-api")
CATALOG = AudienceName("catalog-api")
SCENARIOS = (
    Scenario(LOANS, RoleName("member"), "GET", "/loans/mine", 200),
    Scenario(LOANS, RoleName("member"), "POST", "/loans/2/return", 403),
    Scenario(LOANS, RoleName("member"), "GET", "/loans/overdue", 403),
    Scenario(LOANS, RoleName("librarian"), "POST", "/loans/2/return", 200),
    Scenario(LOANS, RoleName("auditor"), "GET", "/loans/overdue", 200),
    Scenario(LOANS, RoleName("auditor"), "GET", "/loans/mine", 403),
    Scenario(CATALOG, RoleName("curator"), "GET", "/loans/mine", 401),
)


@pytest.mark.parametrize("scenario", SCENARIOS, ids=[scenario.label for scenario in SCENARIOS])
def test_service(scenario: Scenario, tokens: tuple[IssuedToken, ...]) -> None:
    token = scenario.token(tokens)
    if token is None:
        pytest.skip(f"the provider issues no token holding {scenario.role}")
    response = httpx2.request(
        scenario.method,
        f"{E2ESettings.from_environment().service}{scenario.path}",
        headers={"Authorization": f"Bearer {token.raw}"},
    )
    if response.is_server_error and token.for_machine:
        pytest.xfail(USERS_ONLY)
    assert response.status_code == scenario.status, token.label
