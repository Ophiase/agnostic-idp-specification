import time
from datetime import date
from uuid import UUID, uuid4

import jwt
import pytest
from cryptography.hazmat.primitives.asymmetric import rsa
from fastapi.testclient import TestClient
from jwt.algorithms import RSAAlgorithm
from loans_service.access import TokenVerifier
from loans_service.app import LoansApp
from loans_service.loan import Loan
from loans_service.loan_book import LoanBook

ISSUER = "urn:library:test-issuer"
SIGNING_KEY = rsa.generate_private_key(public_exponent=65537, key_size=2048)
CENTRAL = UUID("6f1c2b7e-3d0a-4c55-9a51-0f2a8e4b9d13")
HARBOUR = UUID("0b6d4c1a-8e2f-4f3a-9c7d-5a1e2b3c4d5f")
LONG_AGO, LATER = date(2026, 1, 15), date(2099, 1, 1)


class LocalKeys(jwt.PyJWKClient):
    """The provider's key set, served from memory instead of fetched."""

    def __init__(self) -> None:
        super().__init__("https://id.example.org/keys")  # hardcoded-url: fake, never fetched

    def fetch_data(self) -> dict[str, object]:
        public = RSAAlgorithm.to_jwk(SIGNING_KEY.public_key(), as_dict=True)
        return {"keys": [{**public, "kid": "test", "use": "sig"}]}


@pytest.fixture
def client() -> TestClient:
    book = LoanBook([
        Loan(id=1, title="Middlemarch", borrower="member-1", branch_id=CENTRAL, due=LONG_AGO),
        Loan(id=2, title="Moby-Dick", borrower="member-2", branch_id=CENTRAL, due=LATER),
        Loan(id=3, title="Persuasion", borrower="member-1", branch_id=HARBOUR, due=LATER),
    ])
    return TestClient(LoansApp.build(TokenVerifier(ISSUER, LocalKeys()), book))


def bearer(
    *roles: str,
    sub: str = "member-1",
    client_id: str = "library-web",
    audience: str = "loans-api",
) -> dict[str, str]:
    now = int(time.time())
    claims = {
        "iss": ISSUER,
        "sub": sub,
        "aud": audience,
        "client_id": client_id,
        "roles": list(roles),
        "branch_id": str(CENTRAL),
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


def test_an_unknown_loan_is_not_found(client: TestClient) -> None:
    assert client.post("/loans/9/return", headers=bearer("librarian")).status_code == 404


def test_a_member_cannot_tell_which_loans_exist(client: TestClient) -> None:
    assert client.post("/loans/9/return", headers=bearer("member")).status_code == 403
