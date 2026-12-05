from abc import ABC, abstractmethod
from typing import ClassVar

from agnids.model import Declaration
from agnids.targets.rendered_file import RenderedFile


class Target(ABC):
    name: ClassVar[str]
    summary: ClassVar[str]

    @abstractmethod
    def render(self, declaration: Declaration) -> tuple[RenderedFile, ...]: ...
