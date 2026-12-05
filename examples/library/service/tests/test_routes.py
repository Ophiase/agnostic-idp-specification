import time
from collections.abc import Iterator
from uuid import UUID, uuid4

import jwt
import pytest
from cryptography.hazmat.primitives.asymmetric import rsa
from fastapi.testclient import TestClient
from jwt.algorithms import RSAAlgorithm
from loans_service.app import app
from loans_service.loans import CENTRAL, HARBOUR
from loans_service.token_verifier import TokenVerifier

ISSUER = "urn:library:test-issuer"
SIGNING_KEY = rsa.generate_private_key(public_exponent=65537, key_size=2048)


KEYS = jwt.PyJWKSet.from_dict({
    "keys": [{**RSAAlgorithm.to_jwk(SIGNING_KEY.public_key(), as_dict=True), "kid": "test"}]
})


@pytest.fixture
def client() -> Iterator[TestClient]:
    app.dependency_overrides[TokenVerifier.from_environment] = lambda: TokenVerifier(ISSUER, KEYS)
    yield TestClient(app)
    app.dependency_overrides.clear()


def bearer(
    *roles: str,
    sub: str = "member-1",
    client_id: str = "library-web",
    branch: UUID = CENTRAL,
    audience: str = "loans-api",
) -> dict[str, str]:
    now = int(time.time())
    claims = {
        "iss": ISSUER,
        "sub": sub,
        "aud": audience,
        "client_id": client_id,
        "roles": list(roles),
        "branch_id": str(branch),
        "iat": now,
        "exp": now + 300,
        "jti": str(uuid4()),
    }
    token = jwt.encode(claims, SIGNING_KEY, algorithm="RS256", headers={"kid": "test"})
    return {"Authorization": f"Bearer {token}"}


def test_a_member_sees_only_their_own_loans(client: TestClient) -> None:
    loans = client.get("/loans/mine", headers=bearer("member")).json()
    assert {loan["id"] for loan in loans} == {1, 3}


def test_a_member_cannot_take_a_book_back(client: TestClient) -> None:
    assert client.post("/loans/2/return", headers=bearer("member")).status_code == 403


def test_a_librarian_is_also_a_member(client: TestClient) -> None:
    assert client.get("/loans/mine", headers=bearer("librarian")).status_code == 200


def test_a_librarian_takes_books_back_at_their_branch_only(client: TestClient) -> None:
    assert client.post("/loans/2/return", headers=bearer("librarian")).json()["returned"]
    assert client.post("/loans/3/return", headers=bearer("librarian")).status_code == 403
    assert client.get(f"/branches/{HARBOUR}/loans", headers=bearer("librarian")).status_code == 403


def test_the_overdue_notifier_reads_overdue_loans(client: TestClient) -> None:
    notifier = bearer("auditor", sub="service-account", client_id="overdue-notifier")
    assert [loan["id"] for loan in client.get("/loans/overdue", headers=notifier).json()] == [1]
    assert client.get("/loans/overdue", headers=bearer("librarian")).status_code == 403


def test_a_token_for_another_audience_is_refused(client: TestClient) -> None:
    headers = bearer("member", audience="catalog-api")
    assert client.get("/loans/mine", headers=headers).status_code == 401
