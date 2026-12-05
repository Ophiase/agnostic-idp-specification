from collections.abc import Iterator
from dataclasses import dataclass
from typing import ClassVar

from agnids.model import Audience, ClaimType, Declaration
from agnids.targets.bindings.binding import Binding
from agnids.targets.identifier import Identifier
from agnids.targets.rendered_file import RenderedFile

TYPES = {
    ClaimType.STRING: "String",
    ClaimType.INTEGER: "long",
    ClaimType.BOOLEAN: "boolean",
    ClaimType.STRING_LIST: "java.util.List<String>",
}


@dataclass(frozen=True, slots=True)
class JavaBinding(Binding):
    name: ClassVar[str] = "java"
    summary: ClassVar[str] = (
        "A Java class: per audience a Role enum, its expansion, a Claims record"
    )
    experimental: ClassVar[bool] = True

    def render(self, declaration: Declaration) -> tuple[RenderedFile, ...]:
        universe = Identifier(declaration.name)
        lines = (
            f"package agnids.{universe.snake};",
            "",
            "import java.util.Collection;",
            "import java.util.EnumSet;",
            "import java.util.Set;",
            "",
            f"public final class {universe.pascal}Identity {{",
            f"    private {universe.pascal}Identity() {{}}",
            *(
                line
                for audience in declaration.audiences
                for line in self._audience(audience, declaration)
            ),
            "}",
        )
        return (RenderedFile.lines(f"{universe.pascal}Identity.java", lines),)

    @staticmethod
    def _audience(audience: Audience, declaration: Declaration) -> Iterator[str]:
        name = Identifier(audience.name).pascal
        yield from (
            "",
            f"    public static final class {name} {{",
            f"        private {name}() {{}}",
            "",
        )
        yield f'        public static final String AUDIENCE = "{audience.name}";'
        yield ""
        yield "        public enum Role {"
        constants = [f'{Identifier(role).screaming}("{role}")' for role in audience.role_names]
        yield f"            {', '.join(constants)};"
        yield ""
        yield "            private final String claim;"
        yield ""
        yield "            Role(String claim) { this.claim = claim; }"
        yield ""
        yield "            public String claim() { return claim; }"
        yield ""
        yield "            public Set<Role> implied() {"
        yield "                return switch (this) {"
        for granted in audience.role_names:
            implied = ", ".join(Identifier(role).screaming for role in audience.implied(granted))
            constant = Identifier(granted).screaming
            yield f"                    case {constant} -> EnumSet.of({implied});"
        yield "                };"
        yield "            }"
        yield "        }"
        yield ""
        yield "        public static Set<Role> expand(Collection<String> roles) {"
        yield "            var expanded = EnumSet.noneOf(Role.class);"
        yield "            for (var role : Role.values()) {"
        yield "                if (roles.contains(role.claim)) expanded.addAll(role.implied());"
        yield "            }"
        yield "            return expanded;"
        yield "        }"
        if audience.reads:
            fields = ", ".join(
                f"{TYPES[declaration.claim(claim).type]} {Identifier(claim).camel}"
                for claim in audience.reads
            )
            yield ""
            yield f"        public record Claims({fields}) {{}}"
        yield "    }"
