from abc import ABC, abstractmethod
from pathlib import PurePosixPath
from typing import ClassVar

from agnids.model import Declaration
from agnids.targets.rendered_file import RenderedFile


class Target(ABC):
    name: ClassVar[str]
    summary: ClassVar[str]
    experimental: ClassVar[bool] = False

    @property
    @abstractmethod
    def folder(self) -> PurePosixPath:
        """Where its files go, under the universe's build folder."""

    @abstractmethod
    def render(self, declaration: Declaration) -> tuple[RenderedFile, ...]: ...
