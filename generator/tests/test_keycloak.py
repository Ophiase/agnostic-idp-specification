import json
from pathlib import Path

from agnids.reading import DeclarationReader
from agnids.targets.providers import KeycloakRealm

LIBRARY = Path(__file__).parents[2] / "examples" / "library" / "identity"


def realm() -> dict:
    (rendered,) = KeycloakRealm().render(DeclarationReader().read((LIBRARY,)))
    return json.loads(rendered.content)


def test_every_default_scope_a_client_names_is_in_the_realm() -> None:
    scopes = {scope["name"] for scope in realm()["clientScopes"]}
    named = {
        scope for client in realm()["clients"] for scope in client.get("defaultClientScopes", [])
    }
    assert named <= scopes


def test_the_basic_scope_puts_the_subject_in_every_token() -> None:
    (basic,) = (scope for scope in realm()["clientScopes"] if scope["name"] == "basic")
    assert [mapper["protocolMapper"] for mapper in basic["protocolMappers"]] == ["oidc-sub-mapper"]


def test_a_claim_an_audience_reads_is_an_attribute_only_an_admin_edits() -> None:
    (component,) = realm()["components"]["org.keycloak.userprofile.UserProfileProvider"]
    (config,) = component["config"]["kc.user.profile.config"]
    attributes = {attribute["name"]: attribute for attribute in json.loads(config)["attributes"]}
    assert set(attributes) == {"username", "email", "firstName", "lastName", "branch_id"}
    assert attributes["branch_id"]["permissions"]["edit"] == ["admin"]
