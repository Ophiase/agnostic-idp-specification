from abc import ABC
from pathlib import PurePosixPath

from agnids.targets.target import Target


class Provider(Target, ABC):
    """A target an identity provider applies: its configuration, not code."""

    @property
    def folder(self) -> PurePosixPath:
        return PurePosixPath("providers", self.name)
