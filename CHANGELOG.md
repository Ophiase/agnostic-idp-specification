# Changelog

## 0.1.0 (draft)

- The declaration: `universe.yaml`, one file per audience, one per client.
- The access token, RFC 9068 with one audience and `roles`.
- Profiles for Keycloak, OpenIddict and the normalized token.
- The reference generator: token schemas, Keycloak, mock-oauth2-server and
  OpenIddict; Python, TypeScript, C# and Rust bindings.
- Experimental Terraform for Microsoft Entra ID, Auth0 and Amazon Cognito.
- Java and Go bindings, written quickly: rendered and compiled only.
- An example universe, a public library network, with a FastAPI service run
  behind the mock provider.
- `build/<universe>/` holds `schemas/`, `providers/<name>/` and
  `bindings/<language>/`.
- `just e2e`: Keycloak, OpenIddict and mock-oauth2-server in containers, every token
  they issue held to the declaration.
- Keycloak: the realm declares the `basic` scope, so a user's token has a
  `sub`, and a user profile, so a claim an audience reads survives as an
  admin-only attribute.
