import json
from collections.abc import Iterable

from agnids.json_value import JsonObject
from agnids.model import Claim, ClaimFormat, ClaimType

EVERYONE = {"view": ["admin", "user"], "edit": ["admin", "user"]}
ADMIN_ONLY = {"view": ["admin"], "edit": ["admin"]}
PERSON_NAME = {"length": {"max": 255}, "person-name-prohibited-characters": {}}
UUID_PATTERN = "^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$"
VALIDATORS: dict[ClaimType | ClaimFormat, JsonObject] = {
    ClaimType.INTEGER: {"integer": {}},
    ClaimFormat.EMAIL: {"email": {}},
    ClaimFormat.URI: {"uri": {}},
    ClaimFormat.UUID: {"pattern": {"pattern": UUID_PATTERN, "error-message": "not a UUID"}},
}


class KeycloakUserProfile:
    """The declarative user profile: Keycloak's defaults, and one admin-only attribute per claim."""

    @classmethod
    def component(cls, claims: Iterable[Claim]) -> JsonObject:
        profile = {
            "attributes": [*cls._defaults(), *(cls._attribute(claim) for claim in claims)],
            "groups": [
                {
                    "name": "user-metadata",
                    "displayHeader": "User metadata",
                    "displayDescription": "Attributes, which refer to user metadata",
                }
            ],
        }
        return {
            "providerId": "declarative-user-profile",
            "subComponents": {},
            "config": {"kc.user.profile.config": [json.dumps(profile)]},
        }

    @staticmethod
    def _attribute(claim: Claim) -> JsonObject:
        validations = {
            name: config
            for key in (claim.type, claim.format)
            if key is not None and key in VALIDATORS
            for name, config in VALIDATORS[key].items()
        }
        return {
            "name": claim.name,
            "displayName": claim.summary,
            "validations": validations,
            "permissions": ADMIN_ONLY,
            "multivalued": claim.type is ClaimType.STRING_LIST,
        }

    @staticmethod
    def _defaults() -> list[JsonObject]:
        required = {"roles": ["user"]}
        return [
            {
                "name": "username",
                "displayName": "${username}",
                "validations": {
                    "length": {"min": 3, "max": 255},
                    "username-prohibited-characters": {},
                    "up-username-not-idn-homograph": {},
                },
                "permissions": EVERYONE,
                "multivalued": False,
            },
            {
                "name": "email",
                "displayName": "${email}",
                "validations": {"email": {}, "length": {"max": 255}},
                "required": required,
                "permissions": EVERYONE,
                "multivalued": False,
            },
            *(
                {
                    "name": name,
                    "displayName": f"${{{name}}}",
                    "validations": PERSON_NAME,
                    "required": required,
                    "permissions": EVERYONE,
                    "multivalued": False,
                }
                for name in ("firstName", "lastName")
            ),
        ]
