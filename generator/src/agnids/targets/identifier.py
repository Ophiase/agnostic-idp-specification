from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Identifier:
    """A kebab-case or snake_case name, spelled as each language wants it."""

    name: str

    @property
    def words(self) -> tuple[str, ...]:
        return tuple(self.name.replace("_", "-").split("-"))

    @property
    def pascal(self) -> str:
        return "".join(word.capitalize() for word in self.words)

    @property
    def camel(self) -> str:
        pascal = self.pascal
        return pascal[0].lower() + pascal[1:]

    @property
    def snake(self) -> str:
        return "_".join(self.words)

    @property
    def screaming(self) -> str:
        return self.snake.upper()
