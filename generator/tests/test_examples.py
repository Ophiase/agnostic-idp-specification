import json
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator

from symbolon.reading import DeclarationReader
from symbolon.targets.providers import MockOAuth2, TokenSchema

EXAMPLES = Path(__file__).parents[2] / "examples"
ISSUED_BY_THE_MOCK = {"iss": "urn:mock", "sub": "someone", "exp": 2, "iat": 1, "jti": "token"}


@pytest.mark.parametrize(
    "folder", sorted(EXAMPLES.glob("*/identity")), ids=lambda path: path.parent.name
)
def test_every_mock_token_conforms_to_its_audience_schema(folder: Path) -> None:
    declaration = DeclarationReader().read((folder,))
    schemas = {
        file.path.name.removesuffix(".access-token.schema.json"): json.loads(file.content)
        for file in TokenSchema().render(declaration)
    }
    (config,) = MockOAuth2().render(declaration)
    for issuer in json.loads(config.content)["tokenCallbacks"]:
        validator = Draft202012Validator(schemas[issuer["issuerId"]])
        for mapping in issuer["requestMappings"]:
            claims = {"client_id": "any", **ISSUED_BY_THE_MOCK, **mapping["claims"]}
            assert not list(validator.iter_errors(claims)), mapping["match"]
