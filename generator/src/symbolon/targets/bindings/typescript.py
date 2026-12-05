from collections.abc import Iterator
from dataclasses import dataclass
from typing import ClassVar

from symbolon.model import Audience, ClaimType, Declaration
from symbolon.targets.bindings.identifier import Identifier
from symbolon.targets.rendered_file import RenderedFile
from symbolon.targets.target import Target

TYPES = {
    ClaimType.STRING: "string",
    ClaimType.INTEGER: "number",
    ClaimType.BOOLEAN: "boolean",
    ClaimType.STRING_LIST: "readonly string[]",
}
STANDARD_CLAIMS = (
    ("iss", "string"),
    ("sub", "string"),
    ("exp", "number"),
    ("iat", "number"),
    ("jti", "string"),
    ("client_id", "string"),
    ("roles", "readonly string[]"),
)


@dataclass(frozen=True, slots=True)
class TypeScriptBinding(Target):
    name: ClassVar[str] = "typescript"
    summary: ClassVar[str] = (
        "A TypeScript module: a union of roles, their expansion, the token as an interface"
    )

    def render(self, declaration: Declaration) -> tuple[RenderedFile, ...]:
        lines = tuple(
            line
            for audience in declaration.audiences
            for line in self._audience(audience, declaration)
        )
        return (RenderedFile.lines(f"typescript/{declaration.name}-identity.ts", lines[1:]),)

    @staticmethod
    def _audience(audience: Audience, declaration: Declaration) -> Iterator[str]:
        name = Identifier(audience.name)
        role = f"{name.pascal}Role"
        implied = f"{name.screaming}_IMPLIED"
        union = " | ".join(f'"{role_name}"' for role_name in audience.role_names)
        yield from ("", f'export const {name.screaming} = "{audience.name}" as const;')
        yield f"export type {role} = {union};"
        yield f"export const {implied}: Readonly<Record<{role}, readonly {role}[]>> = {{"
        for granted in audience.role_names:
            roles = ", ".join(f'"{role_name}"' for role_name in audience.implied(granted))
            yield f'  "{granted}": [{roles}],'
        yield "};"
        yield f"export function expand{name.pascal}("
        yield "  roles: readonly string[],"
        yield f"): ReadonlySet<{role}> {{"
        yield "  return new Set("
        yield f"    roles.filter((role): role is {role} => Object.hasOwn({implied}, role))"
        yield f"      .flatMap((role) => {implied}[role]),"
        yield "  );"
        yield "}"
        aud = f'"{audience.name}"'
        yield f"export interface {name.pascal}Token {{"
        yield from (f"  readonly {claim}: {kind};" for claim, kind in STANDARD_CLAIMS)
        yield f"  readonly aud: {aud} | readonly [{aud}];"
        yield "  readonly scope?: string;"
        for claim in audience.reads:
            yield f"  readonly {claim}: {TYPES[declaration.claim(claim).type]};"
        yield "}"
