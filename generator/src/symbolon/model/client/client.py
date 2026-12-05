from dataclasses import dataclass

from symbolon.model.client.auth_method import AuthMethod
from symbolon.model.client.grant import Grant
from symbolon.model.client.grant_type import GrantType
from symbolon.model.names import AudienceName, ClientId


@dataclass(frozen=True, slots=True)
class Client:
    client_id: ClientId
    client_name: str
    grant_types: tuple[GrantType, ...]
    auth_method: AuthMethod
    grants: tuple[Grant, ...]
    redirect_uris: tuple[str, ...] = ()
    post_logout_redirect_uris: tuple[str, ...] = ()

    @property
    def is_public(self) -> bool:
        return self.auth_method is AuthMethod.NONE

    @property
    def acts_for_users(self) -> bool:
        return GrantType.AUTHORIZATION_CODE in self.grant_types

    @property
    def acts_for_itself(self) -> bool:
        return GrantType.CLIENT_CREDENTIALS in self.grant_types

    @property
    def audiences(self) -> tuple[AudienceName, ...]:
        return tuple(grant.audience for grant in self.grants)

    def allows(self, grant_type: GrantType) -> bool:
        return grant_type in self.grant_types
