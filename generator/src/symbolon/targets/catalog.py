from symbolon.targets import Target
from symbolon.targets.bindings import CSharpBinding, PythonBinding, RustBinding, TypeScriptBinding
from symbolon.targets.providers import KeycloakRealm, MockOAuth2, OpenIddictSeed, TokenSchema


class Catalog:
    """Every target the generator knows, by name."""

    @staticmethod
    def targets() -> tuple[Target, ...]:
        return (
            TokenSchema(),
            KeycloakRealm(),
            MockOAuth2(),
            OpenIddictSeed(),
            PythonBinding(),
            TypeScriptBinding(),
            CSharpBinding(),
            RustBinding(),
        )

    @classmethod
    def names(cls) -> tuple[str, ...]:
        return tuple(target.name for target in cls.targets())

    @classmethod
    def select(cls, names: tuple[str, ...]) -> tuple[Target, ...]:
        return tuple(target for target in cls.targets() if not names or target.name in names)
