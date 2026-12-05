from collections.abc import Iterator
from dataclasses import dataclass
from typing import ClassVar

from agnids.model import Audience, ClaimType, Declaration
from agnids.targets.bindings.binding import Binding
from agnids.targets.identifier import Identifier
from agnids.targets.rendered_file import RenderedFile

TYPES = {
    ClaimType.STRING: "string",
    ClaimType.INTEGER: "int64",
    ClaimType.BOOLEAN: "bool",
    ClaimType.STRING_LIST: "[]string",
}


@dataclass(frozen=True, slots=True)
class GoBinding(Binding):
    name: ClassVar[str] = "go"
    summary: ClassVar[str] = (
        "A Go package: a Role type per audience, its expansion, a Claims struct"
    )
    experimental: ClassVar[bool] = True

    def render(self, declaration: Declaration) -> tuple[RenderedFile, ...]:
        package = f"{Identifier(declaration.name).snake.replace('_', '')}identity"
        lines = (
            f"package {package}",
            *(
                line
                for audience in declaration.audiences
                for line in self._audience(audience, declaration)
            ),
        )
        return (RenderedFile.lines(f"{Identifier(declaration.name).snake}_identity.go", lines),)

    @staticmethod
    def _audience(audience: Audience, declaration: Declaration) -> Iterator[str]:
        prefix = Identifier(audience.name).pascal
        role = f"{prefix}Role"

        def member(role_name: str) -> str:
            return f"{prefix}{Identifier(role_name).pascal}"

        width = max(len(member(name)) for name in audience.role_names)

        yield from (
            "",
            f'const {prefix}Audience = "{audience.name}"',
            "",
            f"type {role} string",
            "",
        )
        yield "const ("
        yield from (
            f'\t{member(name).ljust(width)} {role} = "{name}"' for name in audience.role_names
        )
        yield ")"
        yield ""
        yield f"var {Identifier(audience.name).camel}Implied = map[{role}][]{role}{{"
        for granted in audience.role_names:
            implied = ", ".join(member(name) for name in audience.implied(granted))
            yield f"\t{(member(granted) + ':').ljust(width + 1)} {{{implied}}},"
        yield "}"
        yield ""
        yield f"func Expand{prefix}(roles []string) map[{role}]bool {{"
        yield f"\texpanded := map[{role}]bool{{}}"
        yield "\tfor _, name := range roles {"
        yield f"\t\tfor _, role := range {Identifier(audience.name).camel}Implied[{role}(name)] {{"
        yield "\t\t\texpanded[role] = true"
        yield "\t\t}"
        yield "\t}"
        yield "\treturn expanded"
        yield "}"
        if audience.reads:
            yield ""
            yield f"type {prefix}Claims struct {{"
            fields = {Identifier(claim).pascal: claim for claim in audience.reads}
            types = {field: TYPES[declaration.claim(claim).type] for field, claim in fields.items()}
            name_width = max(map(len, fields))
            type_width = max(map(len, types.values()))
            for field, claim in fields.items():
                kind = types[field].ljust(type_width)
                yield f'\t{field.ljust(name_width)} {kind} `json:"{claim}"`'
            yield "}"
