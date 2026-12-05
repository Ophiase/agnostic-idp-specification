from collections.abc import Iterator
from dataclasses import dataclass
from typing import ClassVar

from agnids.model import Audience, ClaimType, Declaration
from agnids.targets.bindings.identifier import Identifier
from agnids.targets.rendered_file import RenderedFile
from agnids.targets.target import Target

HEADER = (
    "from collections.abc import Iterable, Mapping",
    "from enum import StrEnum",
    "from typing import Final, Literal, NotRequired, ReadOnly, TypedDict",
)
TYPES = {
    ClaimType.STRING: "str",
    ClaimType.INTEGER: "int",
    ClaimType.BOOLEAN: "bool",
    ClaimType.STRING_LIST: "list[str]",
}
STANDARD_CLAIMS = (
    ("iss", "str"),
    ("sub", "str"),
    ("exp", "int"),
    ("iat", "int"),
    ("jti", "str"),
    ("client_id", "str"),
    ("roles", "list[str]"),
)


@dataclass(frozen=True, slots=True)
class PythonBinding(Target):
    """Per audience: a StrEnum of roles that expands itself, and the token as a TypedDict."""

    name: ClassVar[str] = "python"
    summary: ClassVar[str] = "A Python module: a StrEnum of roles per audience, a TypedDict token"

    def render(self, declaration: Declaration) -> tuple[RenderedFile, ...]:
        body = tuple(
            line
            for audience in declaration.audiences
            for line in (*self._roles(audience), *self._token(audience, declaration))
        )
        after_imports = body[1:]
        module = f"python/{Identifier(declaration.name).snake}_identity.py"
        return (RenderedFile.lines(module, (*HEADER, *after_imports)),)

    @staticmethod
    def _roles(audience: Audience) -> Iterator[str]:
        name = Identifier(audience.name)
        role = f"{name.pascal}Role"
        table = f"_{name.screaming}_IMPLIED"
        yield from ("", "", f'{name.screaming}: Final = "{audience.name}"')
        yield from ("", "", f"class {role}(StrEnum):")
        yield f'    """The roles of {audience.name}: {audience.summary}."""'
        yield ""
        for role_name in audience.role_names:
            yield f'    {Identifier(role_name).screaming} = "{role_name}"'
        yield from ("", "    @property", f"    def implied(self) -> frozenset[{role}]:")
        yield f"        return {table}[self]"
        yield from ("", "    @classmethod")
        yield f"    def expand(cls, granted: Iterable[str]) -> frozenset[{role}]:"
        yield "        known = (cls(role_name) for role_name in granted if role_name in cls)"
        yield f"        return frozenset[{role}]().union(*(role.implied for role in known))"
        yield from ("", "", f"{table}: Final[Mapping[{role}, frozenset[{role}]]] = {{")
        for granted in audience.role_names:
            implied = ", ".join(
                f"{role}.{Identifier(role_name).screaming}"
                for role_name in audience.implied(granted)
            )
            yield f"    {role}.{Identifier(granted).screaming}: frozenset({{{implied}}}),"
        yield "}"

    @staticmethod
    def _token(audience: Audience, declaration: Declaration) -> Iterator[str]:
        name = Identifier(audience.name)
        aud = f'Literal["{audience.name}"]'
        yield from ("", "", f"class {name.pascal}Token(TypedDict):")
        yield f'    """An access token for {audience.name}, as the standard guarantees it."""'
        yield ""
        yield from (f"    {claim}: ReadOnly[{kind}]" for claim, kind in STANDARD_CLAIMS)
        yield f"    aud: ReadOnly[{aud} | list[{aud}]]"
        yield "    scope: NotRequired[ReadOnly[str]]"
        for claim in audience.reads:
            yield f"    {claim}: ReadOnly[{TYPES[declaration.claim(claim).type]}]"
