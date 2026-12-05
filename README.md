# Agnostic IdP Specification

[![License: Apache 2.0](https://img.shields.io/badge/License-Apache%202.0-green.svg)](LICENSE)
[![Status: draft 0.1](https://img.shields.io/badge/status-draft%200.1-orange.svg)](specification/README.md)
[![RFC 9068](https://img.shields.io/badge/RFC-9068-blue.svg)](https://www.rfc-editor.org/rfc/rfc9068)
[![Justfile](https://img.shields.io/badge/just-available-brightgreen.svg)](https://just.systems/man/en/)
[![Kanon](https://img.shields.io/badge/%3C%3E-Kanon-blueviolet.svg)](.agents/kanon.md)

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

The identity providers a declaration configures, in order of priority:

| Identity provider | Supported |
| --- | --- |
| [Keycloak](providers/keycloak/README.md) | ✅ |
| [OpenIddict](specification/profiles/openiddict.yaml) | ✅ |
| mock-oauth2-server | ✅ |
| Zitadel | ❌ |
| Authentik | ❌ |
| Ory Hydra | ❌ |
| Microsoft Entra ID | ❌ |
| Auth0 and Okta | ❌ |
| Duende IdentityServer | ❌ |
| Spring Authorization Server | ❌ |
| Amazon Cognito | ❌ |

The bindings a service imports, the same whatever the provider:

| Language | Supported |
| --- | --- |
| [Python](bindings/python/README.md) | ✅ |
| [TypeScript](bindings/typescript/README.md) | ✅ |
| [C#](bindings/csharp/README.md) | ✅ |
| [Rust](bindings/rust/README.md) | ✅ |
| Java and Kotlin | ❌ |
| Go | ❌ |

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
| [generator/](generator/README.md) | the reference generator, Python |
| [bindings/](bindings/README.md) | what each language gets, and how a service uses it |
| [providers/](providers/keycloak/README.md) | how a rendered setup is applied to each provider |
| [docs/choices/](docs/choices) | why [Python](docs/choices/generator-language.md) and [YAML](docs/choices/declaration-format.md), and what could replace them |

## Status

A **draft**, version 0.1: the shape is open to discussion, with identity
providers and their hosts first. A shipped provider's setup is rendered and its
shape checked; the live conformance test against running providers is the
next step.

## Contributors

The repository's history names them; the license is
[Apache 2.0](LICENSE).
