# Infra

The service in a container, behind a mock identity provider configured from
the declaration, and the scenarios that hold each client to its access.

```sh
just demo                     # from examples/library: up, scenarios, down
```

```text
client            token        method route            status
library-web       loans-api    GET   /loans/mine      200 ok
library-web       loans-api    POST  /loans/2/return  403 ok
library-web       loans-api    GET   /loans/overdue   403 ok
overdue-notifier  loans-api    GET   /loans/overdue   200 ok
overdue-notifier  loans-api    GET   /loans/mine      403 ok
catalog-importer  catalog-api  GET   /loans/mine      401 ok
```

| File | Holds |
| --- | --- |
| [compose.yaml](compose.yaml) | mock-oauth2-server with the rendered config, and the service built from its [Containerfile](../service/Containerfile) |
| [justfile](justfile) | `up`, `scenarios`, `down`, and `demo` for all three |

- Every token is real: the mock signs it, the service fetches the mock's keys
  and checks signature, issuer, expiry and audience.
- `just demo` needs only Docker, `uv` and `just`: a CI job runs it as is.
- Keycloak is the next provider here; its realm needs the users and the
  user profile that the declaration leaves out
  ([Keycloak](../../../providers/keycloak/README.md)).
