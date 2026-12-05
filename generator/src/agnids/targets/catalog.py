from agnids.targets import Target
from agnids.targets.bindings import (
    CSharpBinding,
    GoBinding,
    JavaBinding,
    PythonBinding,
    RustBinding,
    TypeScriptBinding,
)
from agnids.targets.providers import (
    Auth0Tenant,
    CognitoUserPool,
    EntraId,
    KeycloakRealm,
    MockOAuth2,
    OpenIddictSeed,
    TokenSchema,
)


class Catalog:
    """Every target the generator knows, by name."""

    @staticmethod
    def targets() -> tuple[Target, ...]:
        return (
            TokenSchema(),
            KeycloakRealm(),
            MockOAuth2(),
            OpenIddictSeed(),
            EntraId(),
            Auth0Tenant(),
            CognitoUserPool(),
            PythonBinding(),
            TypeScriptBinding(),
            CSharpBinding(),
            RustBinding(),
            JavaBinding(),
            GoBinding(),
        )

    @classmethod
    def names(cls) -> tuple[str, ...]:
        return tuple(target.name for target in cls.targets())

    @classmethod
    def select(cls, names: tuple[str, ...]) -> tuple[Target, ...]:
        return tuple(target for target in cls.targets() if not names or target.name in names)
