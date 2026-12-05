from pydantic import Field

from symbolon.model import AudienceName, AuthMethod, Client, ClientId, Grant, GrantType, RoleName
from symbolon.reading.documents.document_model import DocumentModel


class ClientDocument(DocumentModel):
    client_name: str
    grant_types: tuple[GrantType, ...] = Field(min_length=1)
    token_endpoint_auth_method: AuthMethod
    audiences: dict[AudienceName, tuple[RoleName, ...]] = Field(min_length=1)
    redirect_uris: tuple[str, ...] = ()
    post_logout_redirect_uris: tuple[str, ...] = ()

    def client(self, client_id: ClientId) -> Client:
        return Client(
            client_id=client_id,
            client_name=self.client_name,
            grant_types=self.grant_types,
            auth_method=self.token_endpoint_auth_method,
            grants=tuple(Grant(audience, roles) for audience, roles in self.audiences.items()),
            redirect_uris=self.redirect_uris,
            post_logout_redirect_uris=self.post_logout_redirect_uris,
        )
