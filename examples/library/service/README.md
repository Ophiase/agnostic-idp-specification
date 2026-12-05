# Loans service

> [!NOTE]
> A usability check, not a template. This service exists to see whether the
> generated binding is pleasant to use in a real service; what it turns up
> goes back into the binding.

The library's `loans-api`, in FastAPI. Every route says which role it needs,
with the enum generated from [loans-api.yaml](../identity/audiences/loans-api.yaml):
no claim path, no provider name, no role spelt as a string.

```python
class LoansRouter:
    def take_back(self, loan_id: int, credential: Credential) -> Loan:
        caller = self._verifier.caller(credential.credentials)
        caller.require(Role.LIBRARIAN)
        caller.require_branch(self._book.get(loan_id).branch_id)
        return self._book.take_back(loan_id)
```

| Class | Holds |
| --- | --- |
| `LoansRouter` | the routes, each one naming the role it needs |
| `TokenVerifier` | signature, issuer, expiry, audience, with the provider's key set |
| `Caller` | who called: subject, client, expanded roles, branch |
| `LoanBook` | the loans, in memory |
| `LoansApp` | the service, assembled from what it depends on |

| Route | Needs | Typical caller |
| --- | --- | --- |
| `GET /loans/mine` | `member` | a reader, through `library-web` |
| `GET /branches/{id}/loans` | `librarian` of that branch | a librarian, through `library-web` |
| `POST /loans/{id}/return` | `librarian` of the loan's branch | a librarian, through `library-web` |
| `GET /loans/overdue` | `auditor` | `overdue-notifier`, with its own credentials |

A librarian may call the member's route too: `librarian` includes `member` in
the declaration, and `LoansApiRole.expand` applies it.

## Run

```sh
just test                     # renders the binding, then runs the route tests
```

The binding, `library_identity.py`, is rendered by `just service-binding` and
never committed: the declaration is its only source. The tests sign their
tokens with a key of their own. Against a provider, `LoansApp.from_environment`
reads `LOANS_API_ISSUER` and `LOANS_API_JWKS_URL`, for
`uvicorn --factory loans_service.app:LoansApp.from_environment`.
