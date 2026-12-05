from collections.abc import Iterator
from dataclasses import dataclass
from typing import ClassVar

from symbolon.model import Audience, ClaimType, Declaration
from symbolon.targets.bindings.identifier import Identifier
from symbolon.targets.rendered_file import RenderedFile
from symbolon.targets.target import Target

TYPES = {
    ClaimType.STRING: "string",
    ClaimType.INTEGER: "long",
    ClaimType.BOOLEAN: "bool",
    ClaimType.STRING_LIST: "IReadOnlyList<string>",
}


@dataclass(frozen=True, slots=True)
class CSharpBinding(Target):
    name: ClassVar[str] = "csharp"
    summary: ClassVar[str] = (
        "A C# file: one static class per audience, its Role enum, Expand and Claims"
    )

    def render(self, declaration: Declaration) -> tuple[RenderedFile, ...]:
        universe = Identifier(declaration.name).pascal
        lines = (
            "using System.Text.Json.Serialization;",
            "",
            f"namespace Symbolon.{universe};",
            *(
                line
                for audience in declaration.audiences
                for line in self._audience(audience, declaration)
            ),
        )
        return (RenderedFile.lines(f"csharp/{universe}Identity.cs", lines),)

    @staticmethod
    def _audience(audience: Audience, declaration: Declaration) -> Iterator[str]:
        def member(role: str) -> str:
            return f"Role.{Identifier(role).pascal}"

        yield from ("", f"public static class {Identifier(audience.name).pascal}", "{")
        members = ", ".join(Identifier(role_name).pascal for role_name in audience.role_names)
        yield f'    public const string Audience = "{audience.name}";'
        yield f"    public enum Role {{ {members} }}"
        yield "    public static readonly IReadOnlyDictionary<string, Role> Names ="
        yield "        new Dictionary<string, Role>"
        yield "    {"
        yield from (
            f'        ["{role_name}"] = {member(role_name)},' for role_name in audience.role_names
        )
        yield "    };"
        yield "    public static readonly IReadOnlyDictionary<Role, Role[]> Implied ="
        yield "        new Dictionary<Role, Role[]>"
        yield "    {"
        for granted in audience.role_names:
            implied = ", ".join(map(member, audience.implied(granted)))
            yield f"        [{member(granted)}] = [{implied}],"
        yield "    };"
        yield "    public static IReadOnlySet<Role> Expand(IEnumerable<string> roles) =>"
        yield "        roles.Where(Names.ContainsKey)"
        yield "            .SelectMany(role => Implied[Names[role]])"
        yield "            .ToHashSet();"
        if audience.reads:
            fields = ", ".join(
                f'[property: JsonPropertyName("{claim}")] {TYPES[declaration.claim(claim).type]} '
                f"{Identifier(claim).pascal}"
                for claim in audience.reads
            )
            yield f"    public sealed record Claims({fields});"
        yield "}"
