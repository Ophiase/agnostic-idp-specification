---
up: "[Symbolon](./README.md)"
next: "[Token](./token.md)"
---

# Declaration

A universe ships one folder, `identity/`, beside its infrastructure:

```text
identity/
├── universe.yaml          # its name, and the claims of its own
├── audiences/
│   └── <aud>.yaml         # one resource server: its roles
└── clients/
    └── <client_id>.yaml   # one OAuth 2.0 client: what it may ask for
```

- A file's name **is** its identifier: `audiences/loans-api.yaml` is
  `aud: loans-api`, `clients/library-web.yaml` is `client_id: library-web`.
- Adding an audience or a client is adding a file: nobody edits a shared list,
  no templating, no merge step.
- Each file is validated by its schema in [schemas/](./schemas); the generator
  then checks every name a file uses is declared.
- Several universes are read together: their audiences, clients and claims are
  **global** names, and a collision is an error, not a merge.

## `universe.yaml`

```yaml
symbolon: "0.1"
name: library
summary: A public library network, its catalog and its loans
claims:
  branch_id:
    summary: The branch the caller works at or borrows from
    type: string
    format: uuid
    example: 6f1c2b7e-3d0a-4c55-9a51-0f2a8e4b9d13
```

- `claims` are the values a service needs beyond RFC 9068, at the top level of
  the token. Their names MUST NOT shadow a registered JWT or RFC 9068 claim.
- `example` is what the mock provider issues; it is never a real value.

## `audiences/<aud>.yaml`

```yaml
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

- `roles` are local to the audience: `admin` on two audiences is two roles.
- `includes` is the hierarchy, and it belongs to the declaration: a provider
  grants a role, the service expands it (see [Token](./token.md#roles)).
- `reads` lists the universe's claims this audience requires in every token.
- `status: planned` marks a role or an audience that is declared ahead of its
  code: generated, so the provider is ready, and flagged in the bindings.

## `clients/<client_id>.yaml`

```yaml
client_name: Nightly overdue notifier
grant_types: [client_credentials]
token_endpoint_auth_method: client_secret_basic
audiences:
  loans-api: [auditor]
```

- The fields are RFC 7591's, named as it names them, so a provider with dynamic
  client registration can take them as they are.
- `audiences` maps each audience the client may ask a token for to the roles
  granted **to the client itself**: empty for a client acting for a user, whose
  roles come from the user.
- A client with `authorization_code` MUST use PKCE with `S256`; it is not a
  field, because there is no other choice.
- A public client (`token_endpoint_auth_method: none`) MUST NOT use
  `client_credentials`.
