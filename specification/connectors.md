---
up: "[Agnids](./README.md)"
next: "[Conformance](./conformance.md)"
---

# Connectors

A connector renders the declaration for one consumer. Two kinds:

- a **provider** connector configures an identity provider so it emits the
  [token](./token.md) as is;
- a **binding** connector writes the code a service imports: its audience, its
  roles, their expansion, its claims.

The reference implementation is the [generator](../generator/README.md);
another implementation is conformant if it renders the same meaning.

## Providers

| Declaration | Keycloak (25+) | mock-oauth2-server | OpenIddict |
| --- | --- | --- | --- |
| universe(s) | one realm | one config | one seed |
| audience | bearer-only client + client scope | one issuer | scope with `Resources` = aud |
| role | client role of the audience | `roles` of a mapping | issued by the host from `ClientRoles` |
| `includes` | composite role | expanded by the service | expanded by the service |
| `default_role` | realm default role | mapping for any client | `DefaultUserRoles` |
| claim | admin-only user-profile attribute + user-attribute mapper | the declared `example` | issued by the host |
| `aud` | audience mapper | mapping claim | resource of the scope |
| `roles` | client-role mapper, claim `roles` | mapping claim | `role` claim, see the profile |
| client, user-facing | standard flow, PKCE S256 | interactive login | `ft:pkce`, `ept:authorization` |
| client, itself | service account + its roles | mapping on `client_id` | `gt:client_credentials` |
| `client_id` claim | hardcoded-claim mapper | mapping claim | issued by the server |

- Keycloak: one realm per universe, applied as
  [its page](../providers/keycloak/README.md) describes; every client keeps
  only the `basic` default scope, so its tokens carry no `realm_access` or
  `resource_access`. The realm declares `basic` itself, with the
  `oidc-sub-mapper` of Keycloak 25: a realm import that lists its client
  scopes gets none of the built-in ones, and without it a user's token has
  no `sub`.
- mock-oauth2-server: mappings match on the `client_id` form parameter, so a
  machine client sends it in the body (`client_secret_post`) against the mock.
- OpenIddict: the seed holds the descriptors the application and scope
  managers take; the roles are the host's to issue, which is why OpenIddict
  also has a [profile](./profiles/openiddict.yaml). The
  [reference host](../e2e/providers/openiddict/host) issues the standard
  token: `roles` always a list, a confidential client authenticated by a
  secret it is given.

Entra ID, Auth0 and Cognito have experimental connectors, rendered as
Terraform; their pages in [providers/](../providers) list where their
tokens still differ from the standard.

The providers planned next, and their order, are in the
[support table](../README.md#support). A provider is added with its profile
first, then its connector.

## Bindings

Every binding exposes, per audience, under the language's own names:

| Element | Python | TypeScript | C# | Rust |
| --- | --- | --- | --- | --- |
| audience | `LOANS_API` | `LOANS_API` | `LoansApi.Audience` | `loans_api::AUDIENCE` |
| roles | `LoansApiRole`, a `StrEnum` | `LoansApiRole`, a union | `LoansApi.Role`, an enum | `loans_api::Role` |
| roles a role implies | `LoansApiRole.implied` | `LOANS_API_IMPLIED` | `LoansApi.Implied` | `Role::implied` |
| expand granted roles | `LoansApiRole.expand` | `expandLoansApi` | `LoansApi.Expand` | `loans_api::expand` |
| the token | `LoansApiToken`, a read-only `TypedDict` | `LoansApiToken` | `LoansApi.Claims`, declared claims | `loans_api::Claims`, declared claims |

- Expansion ignores a role the audience does not declare: a provider's own
  roles (`offline_access`, `default-roles-*`) fall away without a profile.
- The expansion table is computed by the generator: no binding walks a graph
  at runtime.
- Java (`LibraryIdentity.LoansApi.Role`) and Go (`LoansApiRole`,
  `ExpandLoansApi`) follow the same shape, written quickly.
- What each language does with them is in [bindings/](../bindings/README.md).
