# End-to-end

Each provider runs in a container with its rendered configuration, the
loans service behind it, and every token it issues is held to the
declaration, then used on the service. It needs Docker, so `just test`
leaves it out.

```sh
just e2e                  # every provider
just e2e keycloak run     # one: up, test, down
```

## The tokens

Every client gets a token for every audience it is granted, and one
seeded user per role gets a token for that role's audience. Each token is:

- **signed**: the provider's keys verify it, with the audience's `iss` and
  `aud`;
- **conformant**: it validates against the audience's token schema;
- **granted**: it carries every role the declaration grants its holder.

## The service

Each call carries the narrowest token holding the role:

| Token holds | Call | Status |
| --- | --- | --- |
| `member` on `loans-api` | `GET /loans/mine` | 200 |
| `member` on `loans-api` | `POST /loans/2/return` | 403 |
| `member` on `loans-api` | `GET /loans/overdue` | 403 |
| `librarian` on `loans-api` | `POST /loans/2/return` | 200 |
| `auditor` on `loans-api` | `GET /loans/overdue` | 200 |
| `auditor` on `loans-api` | `GET /loans/mine` | 403 |
| `curator` on `catalog-api` | `GET /loans/mine` | 401 |

A call is skipped when no token holds the role: the mock issues none with
`librarian`. A machine token missing a claim the audience reads fails as
expected until the declaration can say which claims only users hold.

## A provider

A folder with a `compose.yaml` and a justfile that sets the provider's
name, port and issuer, then imports [provider.just](provider.just); a
`LiveProvider` in [tests/live/](tests/live) says how to seed it and get
its tokens. What the declaration leaves out is made at run time: users
named `<audience>-<role>` with every claim at its `example`, Keycloak's
generated secrets read back, a key pair for `private_key_jwt`.

OpenIddict is a library, so [its host](providers/openiddict/host) is part
of the test: it imports the seed, signs a user in by `login_hint`, and
authenticates every confidential client by one secret, `private_key_jwt`
included.
