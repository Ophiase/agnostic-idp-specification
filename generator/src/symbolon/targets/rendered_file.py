import json
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from typing import Self

from symbolon.json_value import JsonValue


@dataclass(frozen=True, slots=True)
class RenderedFile:
    path: PurePosixPath
    content: str

    @classmethod
    def json(cls, path: str, document: JsonValue) -> Self:
        return cls(PurePosixPath(path), json.dumps(document, indent=2, ensure_ascii=False) + "\n")

    @classmethod
    def lines(cls, path: str, lines: tuple[str, ...]) -> Self:
        return cls(PurePosixPath(path), "\n".join(lines) + "\n")

    def write(self, root: Path) -> Path:
        target = root / self.path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(self.content)
        return target
