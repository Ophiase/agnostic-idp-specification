# Agnostic IdP Specification

[![License: Apache 2.0](https://img.shields.io/badge/License-Apache%202.0-green.svg)](LICENSE)
[![Status: draft 0.1](https://img.shields.io/badge/status-draft%200.1-orange.svg)](specification/README.md)
[![RFC 9068](https://img.shields.io/badge/RFC-9068-blue.svg)](https://www.rfc-editor.org/rfc/rfc9068)
[![Justfile](https://img.shields.io/badge/just-available-brightgreen.svg)](https://just.systems/man/en/)
[![Kanon](https://img.shields.io/badge/%3C%3E-Kanon-blueviolet.svg)](.agents/kanon.md)

> [!WARNING]
> A draft, written mostly by AI agents under a maintainer's direction. Not
> vibe-coded: every change passes the same gate, and [how it is
> built](#how-it-is-built) says what that gate holds.

**Declare what your services expect from a JWT once. Derive the identity
provider's setup, and the code that reads the token, from it.**

The token is already standard (RFC 9068). What each service expects from it
is not: it lives in a provider's console, in a realm export, in a
`realm_access.roles` path hardcoded in three services, and in a document
nobody updates. Changing provider means finding all of it.

Agnids makes the identity provider **cattle, not a pet**: an application
engineer writes a ten-line file per API, and never meets a realm, a mapper or
a claim path.

## Summary

- [How it works](#how-it-works)
- [Support](#support)
- [The declaration](#the-declaration)
- [Quickstart](#quickstart)
- [Layout](#layout)
- [Status](#status)
- [Contributors](#contributors)

## How it works

```mermaid
%%{init: {"flowchart": {"rankSpacing": 40, "nodeSpacing": 12, "padding": 6}}}%%
graph LR
    subgraph declaration ["`**Declaration**: identity/`"]
        direction TB
        universe["universe.yaml"]
        audiences["audiences/*.yaml"]
        clients["clients/*.yaml"]
        universe ~~~ audiences ~~~ clients
    end
    generator{{"agnids build"}}
    subgraph providers ["`**Providers**`"]
        direction LR
        keycloak(["Keycloak"]) ~~~ mock(["mock-oauth2"])
        openiddict(["OpenIddict"]) ~~~ others(["Zitadel, …"])
    end
    subgraph bindings ["`**Bindings**`"]
        direction LR
        python["Py"] ~~~ typescript["TS"]
        csharp["C#"] ~~~ rust["Rust"]
    end
    schema[("RFC 9068<br/>schemas")]
    services(["Your services"])
    declaration --> generator
    generator -->|configures| providers
    generator -->|types| bindings
    generator -->|validates| schema
    providers -->|JWT| services
    bindings -.- services
    classDef file fill:#5c6bc0,stroke:#3949ab,color:#ffffff
    classDef tool fill:#00838f,stroke:#005662,color:#ffffff
    classDef provider fill:#2f6f8f,stroke:#1d4a60,color:#ffffff
    classDef planned fill:#fff8e1,stroke:#ff8f00,color:#5d4037,stroke-dasharray:4 3
    classDef artifact fill:#b8732a,stroke:#7f4e1a,color:#ffffff
    classDef outside fill:#5f6b7a,stroke:#3c4652,color:#ffffff
    class universe,audiences,clients file
    class generator,python,typescript,csharp,rust tool
    class keycloak,mock,openiddict provider
    class others planned
    class schema artifact
    class services outside
    style declaration fill:none,stroke:#3949ab,stroke-dasharray:4 3
    style providers fill:none,stroke:#1d4a60,stroke-dasharray:4 3
    style bindings fill:none,stroke:#005662,stroke-dasharray:4 3
```

A solid arrow is rendered by the generator or sent at runtime; the dotted line
is a service importing its binding. The pale node is planned.

- **One half, the declaration**: the roles of each API, the clients that call
  it, the claims it reads. Owned by the team that owns the services.
- **The other half, the provider**: its configuration is rendered, never
  hand-edited. Swapping provider is rendering another target and running the
  [conformance test](specification/conformance.md).
- **The code** stops knowing which provider issued the token: the binding
  says which audience, which roles, what they include.

## Support

The identity providers a declaration configures, by adoption:

| Identity provider | Adoption | Priority | Supported |
| --- | --- | --- | --- |
| [Keycloak](providers/keycloak/README.md) | very high, open source | | ✅ ⭐ |
| [OpenIddict](e2e/providers/openiddict/host) | .NET hosts | | ✅ |
| mock-oauth2-server | tests | | ✅ |
| [Microsoft Entra ID](providers/entra-id/README.md) | very high, enterprise | 1 | 🟠 |
| [Auth0](providers/auth0/README.md) | very high, SaaS | 1 | 🟠 |
| Okta | very high, enterprise | 1 | ❌ |
| [Amazon Cognito](providers/cognito/README.md) | high, AWS | 2 | 🟠 |
| Google Identity Platform | high, Google Cloud and Firebase | 2 | ❌ |
| Zitadel | growing, open source | 3 | ❌ |
| Authentik | growing, self-hosted | 3 | ❌ |
| Duende IdentityServer | .NET hosts | 4 | ❌ |
| Ory Hydra | cloud-native | 4 | ❌ |
| Spring Authorization Server | JVM hosts | 4 | ❌ |

- ⭐ **used by the maintainers**: run every day, beyond what the tests
  catch.
- ✅ **tested live**: [`just e2e`](e2e/README.md) holds its tokens to the
  declaration.
- 🟡 **rendered**: the setup's shape is checked, its tokens are not.
- 🟠 **experimental**: the Terraform passes `terraform validate`, was never
  applied, and its tokens differ as its page lists.
- **Adoption** is an estimate; a **priority** is a tier, unordered within.
- A cloud provider runs in no container: its live test needs an account.

The bindings a service imports, whatever the provider, by adoption among
services that check tokens themselves:

| Language | Adoption for services checking tokens | Priority | Supported |
| --- | --- | --- | --- |
| [Python](bindings/python/README.md) | very high, FastAPI and Django | | ✅ ⭐ |
| [TypeScript](bindings/typescript/README.md) | very high, Node and NestJS | | ✅ |
| [C#](bindings/csharp/README.md) | very high, ASP.NET Core | | ✅ |
| [Rust](bindings/rust/README.md) | growing, niche | | ✅ |
| Java and Kotlin | very high, Spring Security | 1 | 🟣 |
| Go | high, microservices and gateways | 2 | 🟣 |
| PHP | high on the web, sessions more often than tokens | 3 | ❌ |
| Ruby | medium, sessions more often than tokens | 4 | ❌ |

- ✅ type-checked or compiled by `just bindings`, documented.
- 🟣 **written quickly**: rendered and compiled, never used by a service;
  not a focus.
- ⭐ used by the maintainers.

## The declaration

One file per API, its name is the token's `aud`:

```yaml
# identity/audiences/loans-api.yaml
summary: Borrow, return and follow loans, branch by branch
reads: [branch_id]
roles:
  librarian:
    can: Lend and take back for anyone at the branch
    includes: [member]
  member:
    can: Borrow, renew and see its own loans
default_role: member
```

One file per client, with RFC 7591's field names:

```yaml
# identity/clients/overdue-notifier.yaml
client_name: Nightly overdue notifier
grant_types: [client_credentials]
token_endpoint_auth_method: client_secret_basic
audiences:
  loans-api: [auditor]
```

The token every service may then rely on, whatever issued it:

```json
{
  "iss": "https://id.example.org/realms/library",
  "sub": "4b1f…",
  "aud": "loans-api",
  "client_id": "library-web",
  "roles": ["librarian"],
  "branch_id": "6f1c2b7e-3d0a-4c55-9a51-0f2a8e4b9d13",
  "exp": 1765000000, "iat": 1764996400, "jti": "a9c…"
}
```

The standard itself is short: [specification/](specification/README.md).

## Quickstart

[uv](https://docs.astral.sh/uv/) and [just](https://just.systems/man/en/) are
the prerequisites.

```sh
just install
just validate                 # the example declaration against the standard
just build                    # every target into build/library/
just bindings                 # compile the bindings with the toolchains present
```

Any folder:

```sh
uv run agnids build path/to/identity --target keycloak --target python
```

## Layout

| Folder | Holds |
| --- | --- |
| [specification/](specification/README.md) | the standard: pages, [schemas](specification/schemas), [profiles](specification/profiles) |
| [examples/library/](examples/library/identity) | a neutral universe: a catalog, loans, three clients |
| [examples/library/service/](examples/library/service/README.md) | the loans API in FastAPI: a check that the binding is usable in practice |
| [examples/library/infra/](examples/library/infra/README.md) | `just demo`: the service behind a provider, through [e2e/](e2e/README.md) |
| [generator/](generator/README.md) | the reference generator, Python |
| [bindings/](bindings/README.md) | what each language gets, and how a service uses it |
| [providers/](providers) | per provider: what is rendered, how it is applied, how its token differs |
| [docs/choices/](docs/choices) | why [Python](docs/choices/generator-language.md) and [YAML](docs/choices/declaration-format.md), and what could replace them |

## Status

A **draft**, version 0.1: the shape is open to discussion, with identity
providers and their hosts first. Keycloak, OpenIddict and the mock are tested
live by [`just e2e`](e2e/README.md); the others are rendered and checked
for shape only.

## How it is built

Mostly by AI agents, held by rules and checks rather than by review alone:

- [AGENTS.md](AGENTS.md): the instructions every agent reads first, the
  order a change follows, and what it must never do.
- [.agents/rules/](.agents/rules) and [.agents/portable/rules/](.agents/portable/rules):
  typing, layout, comments, configuration; each rule has a check in
  [.agents/checks/](.agents/checks).
- `just agent gate`: lint, types, tests, the example, the bindings, the
  markdown, then every check on the changed files. Nothing is declared done
  before it passes.
- `just e2e`: the providers run in containers, and their real tokens are
  held to the declaration.

Taking the project over means keeping that gate green; the rules say why
each check exists.

## Contributors

- **Phorcys** ([@Ophiase](https://github.com/Ophiase)): author

The license is [Apache 2.0](LICENSE).
