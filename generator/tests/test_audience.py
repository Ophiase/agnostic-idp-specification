from symbolon.model import Audience, AudienceName, Role, RoleName

OWNER, EDITOR, VIEWER = RoleName("owner"), RoleName("editor"), RoleName("viewer")


def test_implied_roles_are_transitive_and_survive_a_cycle() -> None:
    audience = Audience(
        name=AudienceName("archive-api"),
        summary="",
        roles=(
            Role(OWNER, "", includes=(EDITOR,)),
            Role(EDITOR, "", includes=(VIEWER, OWNER)),
            Role(VIEWER, ""),
        ),
    )
    assert audience.implied(OWNER) == (OWNER, EDITOR, VIEWER)
    assert audience.implied(VIEWER) == (VIEWER,)
