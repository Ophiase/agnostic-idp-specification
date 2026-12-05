from collections import Counter
from collections.abc import Iterator
from dataclasses import dataclass

from symbolon.model import Audience, ClaimName, Client, Declaration, GrantType
from symbolon.reading.declaration_error import DeclarationError


@dataclass(frozen=True, slots=True)
class Consistency:
    """The rules a schema cannot see: every name a file uses is declared somewhere."""

    declaration: Declaration

    def check(self) -> None:
        problems = tuple(self._problems())
        if problems:
            raise DeclarationError(problems)

    def _problems(self) -> Iterator[str]:
        yield from self._duplicates()
        claims = {claim.name for claim in self.declaration.claims}
        for audience in self.declaration.audiences:
            yield from self._audience(audience, claims)
        for client in self.declaration.clients:
            yield from self._client(client)

    def _duplicates(self) -> Iterator[str]:
        for kind, names in (
            ("audience", [audience.name for audience in self.declaration.audiences]),
            ("client", [client.client_id for client in self.declaration.clients]),
            ("claim", [claim.name for claim in self.declaration.claims]),
        ):
            for name, count in Counter(names).items():
                if count > 1:
                    yield f"{kind} {name}: declared by {count} universes"

    @staticmethod
    def _audience(audience: Audience, claims: set[ClaimName]) -> Iterator[str]:
        known = set(audience.role_names)
        for role in audience.roles:
            for included in set(role.includes) - known:
                yield f"audience {audience.name}: {role.name} includes unknown role {included}"
        if audience.default_role and audience.default_role not in known:
            yield f"audience {audience.name}: unknown default_role {audience.default_role}"
        for claim in set(audience.reads) - claims:
            yield f"audience {audience.name}: reads undeclared claim {claim}"

    def _client(self, client: Client) -> Iterator[str]:
        audiences = {audience.name: audience for audience in self.declaration.audiences}
        for grant in client.grants:
            if grant.audience not in audiences:
                yield f"client {client.client_id}: unknown audience {grant.audience}"
                continue
            for role in set(grant.roles) - set(audiences[grant.audience].role_names):
                yield f"client {client.client_id}: {grant.audience} has no role {role}"
            if grant.roles and not client.acts_for_itself:
                yield f"client {client.client_id}: roles granted without client_credentials"
        if client.is_public and client.allows(GrantType.CLIENT_CREDENTIALS):
            yield f"client {client.client_id}: a public client cannot use client_credentials"
        if client.acts_for_users and not client.redirect_uris:
            yield f"client {client.client_id}: authorization_code needs redirect_uris"
