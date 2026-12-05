---
up: "[Symbolon](./README.md)"
next: "[Connectors](./connectors.md)"
---

# Token

What a service may rely on in a JWT access token, whatever issued it:
[access-token.schema.json](./schemas/access-token.schema.json), narrowed per
audience by the generator.

| Claim | Required | From | Meaning |
| --- | --- | --- | --- |
| `iss` | yes | RFC 9068 | the issuer, an environment's choice |
| `sub` | yes | RFC 9068 | the user, or the client acting for itself |
| `aud` | yes | RFC 9068 | **one** audience |
| `exp`, `iat` | yes | RFC 9068 | lifetime |
| `jti` | yes | RFC 9068 | the token's identifier |
| `client_id` | yes | RFC 9068 | the client that asked for it |
| `scope` | no | RFC 9068 | as granted |
| `roles` | yes | RFC 9068, RFC 7643 | the roles granted on `aud`, possibly empty |
| declared claims | per audience | `universe.yaml` | what the audience `reads` |

A provider MAY add other claims; a service MUST ignore what it does not read.

## One token, one audience

- A client asks a token for one audience: `scope=<aud>`, or the RFC 8707
  `resource` parameter where the provider supports it.
- `roles` therefore never needs a prefix: `admin` in a `loans-api` token is
  `loans-api`'s admin.
- A token for one audience never opens another: the service checks `aud`
  before anything else.

## Roles

- A token carries the roles **granted**. The service expands them with the
  declared `includes`, through its binding: `librarian` reads as
  `librarian` and `member`.
- A provider MAY expand them already (Keycloak composite roles do); expansion
  is idempotent, so both are conformant.
- So a provider that cannot nest roles still works, and the hierarchy is
  reviewed where the code is.

## How many issuers

How many issuers serve a set of audiences is the environment's choice, not
the declaration's. One Keycloak realm for every audience, one issuer per
audience in the mock, one OpenIddict server: the token is the same.

## Normalized, or read through a profile

- A provider configured by the generator emits this token as is: the
  [normalized](./profiles/normalized.yaml) profile.
- A provider nobody may reconfigure is read through its profile
  ([profiles/](./profiles)): where it puts the roles, in which shape, which
  roles it adds on its own. The service's runtime normalizes the token with it,
  then validates it.
