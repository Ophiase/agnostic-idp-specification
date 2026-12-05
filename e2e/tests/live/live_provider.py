import time
from abc import ABC, abstractmethod
from typing import ClassVar

import httpx2

from agnids.model import Declaration
from agnids.model.names import AudienceName
from live.issued_token import IssuedToken


class LiveProvider(ABC):
    """A provider running with the rendered configuration, issuing real tokens."""

    name: ClassVar[str]

    def __init__(self, declaration: Declaration, server: str) -> None:
        self.declaration = declaration
        self.server = server

    @abstractmethod
    def issuer(self, audience: AudienceName) -> str: ...

    @abstractmethod
    def jwks_url(self, audience: AudienceName) -> str: ...

    @abstractmethod
    def tokens(self) -> tuple[IssuedToken, ...]:
        """Every token the provider issues for the declaration, seeding what it needs first."""

    def wait_until_ready(self, timeout_seconds: float = 120) -> None:
        first = self.declaration.audiences[0].name
        discovery = f"{self.issuer(first).rstrip('/')}/.well-known/openid-configuration"
        deadline = time.monotonic() + timeout_seconds
        while not self._answers(discovery):
            if time.monotonic() > deadline:
                raise TimeoutError(f"{self.name} did not answer {discovery}")
            time.sleep(1)

    @staticmethod
    def _answers(url: str) -> bool:
        try:
            return httpx2.get(url).is_success
        except httpx2.TransportError:
            return False
