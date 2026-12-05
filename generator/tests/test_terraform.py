import json
from pathlib import Path

from agnids.reading import DeclarationReader
from agnids.targets import Target
from agnids.targets.providers import Auth0Tenant, CognitoUserPool, EntraId

LIBRARY = Path(__file__).parents[2] / "examples" / "library" / "identity"


def content(target: Target) -> str:
    (rendered,) = target.render(DeclarationReader().read((LIBRARY,)))
    return rendered.content


def test_entra_role_ids_survive_a_render_and_never_collide() -> None:
    assert content(EntraId()) == content(EntraId())
    applications = json.loads(content(EntraId()))["resource"]["azuread_application"]
    ids = [role["id"] for app in applications.values() for role in app.get("app_role", [])]
    assert len(ids) == len(set(ids))


def test_an_entra_machine_client_is_assigned_its_roles() -> None:
    assignments = json.loads(content(EntraId()))["resource"]["azuread_app_role_assignment"]
    assert set(assignments) == {
        "overdue_notifier_loans_api_auditor",
        "catalog_importer_catalog_api_curator",
    }


def test_an_auth0_role_carries_every_role_it_includes() -> None:
    permissions = json.loads(content(Auth0Tenant()))["resource"]["auth0_role_permissions"]
    granted = {
        permission["name"] for permission in permissions["loans_api_librarian"]["permissions"]
    }
    assert granted == {"librarian", "member"}


def test_a_cognito_machine_client_asks_its_roles_as_scopes() -> None:
    clients = json.loads(content(CognitoUserPool()))["resource"]["aws_cognito_user_pool_client"]
    assert clients["overdue_notifier"]["allowed_oauth_scopes"] == ["loans-api/auditor"]
    assert clients["overdue_notifier"]["allowed_oauth_flows"] == ["client_credentials"]


def test_every_client_maps_to_the_id_its_provider_gives() -> None:
    for target in (EntraId(), Auth0Tenant(), CognitoUserPool()):
        outputs = json.loads(content(target))["output"]
        assert set(outputs) == {
            "library_web_client_id",
            "overdue_notifier_client_id",
            "catalog_importer_client_id",
        }
