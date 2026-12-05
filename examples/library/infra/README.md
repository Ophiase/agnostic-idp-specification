# Infra

The service runs in a container behind a provider configured from the
declaration, and each route is called with real tokens. Both live in the
[end-to-end test](../../../e2e/README.md), so a provider has one compose
file only.

```sh
just demo                     # from examples/library: behind mock-oauth2
just infra demo keycloak      # behind Keycloak
```

The scenarios and what they hold are in the
[end-to-end README](../../../e2e/README.md#the-service).
