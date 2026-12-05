from collections.abc import Iterator
from dataclasses import dataclass
from typing import ClassVar

from symbolon.model import Audience, ClaimType, Declaration
from symbolon.targets.bindings.identifier import Identifier
from symbolon.targets.rendered_file import RenderedFile
from symbolon.targets.target import Target

TYPES = {
    ClaimType.STRING: "String",
    ClaimType.INTEGER: "i64",
    ClaimType.BOOLEAN: "bool",
    ClaimType.STRING_LIST: "Vec<String>",
}


@dataclass(frozen=True, slots=True)
class RustBinding(Target):
    name: ClassVar[str] = "rust"
    summary: ClassVar[str] = (
        "A Rust module per audience: a Role enum, its expansion, a Claims struct"
    )

    def render(self, declaration: Declaration) -> tuple[RenderedFile, ...]:
        lines = tuple(
            line
            for audience in declaration.audiences
            for line in self._audience(audience, declaration)
        )
        module = Identifier(declaration.name).snake
        return (RenderedFile.lines(f"rust/{module}_identity.rs", lines[1:]),)

    @staticmethod
    def _audience(audience: Audience, declaration: Declaration) -> Iterator[str]:
        def variant(role: str) -> str:
            return f"Self::{Identifier(role).pascal}"

        yield from ("", f"pub mod {Identifier(audience.name).snake} {{")
        members = ", ".join(Identifier(role_name).pascal for role_name in audience.role_names)
        yield f'    pub const AUDIENCE: &str = "{audience.name}";'
        yield ""
        yield "    #[derive(Debug, Clone, Copy, PartialEq, Eq, Hash, PartialOrd, Ord)]"
        yield f"    pub enum Role {{ {members} }}"
        yield ""
        yield "    impl Role {"
        yield "        pub fn parse(name: &str) -> Option<Self> {"
        yield "            match name {"
        yield from (
            f'                "{role_name}" => Some({variant(role_name)}),'
            for role_name in audience.role_names
        )
        yield "                _ => None,"
        yield "            }"
        yield "        }"
        yield ""
        yield "        pub fn implied(self) -> &'static [Role] {"
        yield "            match self {"
        for granted in audience.role_names:
            implied = ", ".join(
                f"Role::{Identifier(role_name).pascal}" for role_name in audience.implied(granted)
            )
            yield f"                {variant(granted)} => &[{implied}],"
        yield "            }"
        yield "        }"
        yield "    }"
        yield ""
        yield "    pub fn expand<'a>("
        yield "        roles: impl IntoIterator<Item = &'a str>,"
        yield "    ) -> std::collections::BTreeSet<Role> {"
        yield "        roles"
        yield "            .into_iter()"
        yield "            .filter_map(Role::parse)"
        yield "            .flat_map(|role| role.implied().iter().copied())"
        yield "            .collect()"
        yield "    }"
        if audience.reads:
            yield ""
            yield '    #[cfg_attr(feature = "serde", derive(serde::Deserialize))]'
            yield "    #[derive(Debug, Clone)]"
            yield "    pub struct Claims {"
            for claim in audience.reads:
                yield f"        pub {claim}: {TYPES[declaration.claim(claim).type]},"
            yield "    }"
        yield "}"
