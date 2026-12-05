import os
from dataclasses import dataclass
from pathlib import Path
from typing import Self


@dataclass(frozen=True, slots=True)
class E2ESettings:
    """The provider under test, the service behind it and where they listen, as exported."""

    provider: str
    server: str
    service: str
    identity: Path

    @classmethod
    def from_environment(cls) -> Self:
        return cls(
            provider=os.environ["E2E_PROVIDER"],
            server=os.environ["E2E_SERVER"],
            service=os.environ["E2E_SERVICE"],
            identity=Path(os.environ["E2E_IDENTITY"]),
        )
