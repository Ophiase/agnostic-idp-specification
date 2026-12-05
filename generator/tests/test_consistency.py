import pytest

from symbolon.model import (
    Audience,
    AudienceName,
    AuthMethod,
    Client,
    ClientId,
    Declaration,
    Grant,
    GrantType,
    Role,
    RoleName,
    UniverseName,
)
from symbolon.reading import DeclarationError
from symbolon.reading.consistency import Consistency

ARCHIVE = AudienceName("archive-api")


def test_a_grant_of_an_undeclared_role_is_reported() -> None:
    declaration = Declaration(
        universes=(UniverseName("archive"),),
        claims=(),
        audiences=(Audience(ARCHIVE, "", roles=(Role(RoleName("viewer"), ""),)),),
        clients=(
            Client(
                client_id=ClientId("indexer"),
                client_name="",
                grant_types=(GrantType.CLIENT_CREDENTIALS,),
                auth_method=AuthMethod.PRIVATE_KEY_JWT,
                grants=(Grant(ARCHIVE, (RoleName("owner"),)),),
            ),
        ),
    )
    with pytest.raises(DeclarationError, match="archive-api has no role owner"):
        Consistency(declaration).check()
