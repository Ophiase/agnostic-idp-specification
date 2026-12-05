# Python binding

`agnids build <identity> --target python` writes `<universe>_identity.py`:
standard library only, Python 3.14 or later: annotations are lazy (PEP
649), so a role enum names itself without quotes.

```python
from library_identity import LOANS_API, LoansApiRole, LoansApiToken


def librarian_only(token: LoansApiToken) -> None:
    if LoansApiRole.LIBRARIAN not in LoansApiRole.expand(token["roles"]):
        raise PermissionError(f"{token['sub']} is no librarian of {LOANS_API}")
```

| Generated | Type | Gives |
| --- | --- | --- |
| `LOANS_API` | `Final`, the literal `"loans-api"` | the `aud` to check, the JWT library's `audience=` |
| `LoansApiRole` | `StrEnum` | one member per declared role |
| `LoansApiRole.implied` | `frozenset[LoansApiRole]` | the role and every role it includes |
| `LoansApiRole.expand` | `frozenset[LoansApiRole]` | the granted roles of a token, expanded; unknown ones dropped |
| `LoansApiToken` | read-only `TypedDict` | the RFC 9068 claims, `aud` as a literal, the declared claims |

- Check the signature, `exp` and `aud` with the JWT library already in use,
  then hand its payload to the code typed as `LoansApiToken`.
- A role removed from the declaration is a type error wherever it was named;
  a claim renamed is one wherever it was read.
