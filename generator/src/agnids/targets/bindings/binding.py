from abc import ABC
from pathlib import PurePosixPath

from agnids.targets.target import Target


class Binding(Target, ABC):
    """A target a service imports: code in one language."""

    @property
    def folder(self) -> PurePosixPath:
        return PurePosixPath("bindings", self.name)
