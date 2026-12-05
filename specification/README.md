# Symbolon 0.1 (draft)

What a universe of services needs from an identity provider, declared once,
in files no provider owns.

- a *symbolon* (σύμβολον): a token broken in two, each party keeping a half;
  the halves matching proved who was who
- here the declaration is one half, the provider's configuration the other:
  the generator cuts both from the same piece
- the provider becomes **cattle**: replacing it is a new target, not a
  rewrite of every service

## Read

1. [Declaration](./declaration.md): the `identity/` folder a universe ships
2. [Token](./token.md): the access token every service may rely on
3. [Connectors](./connectors.md): from the declaration to providers and code
4. [Conformance](./conformance.md): how a provider, a token or a binding is
   checked

## Words

| Word | Meaning |
| --- | --- |
| universe | services built, versioned and deployed together; one `identity/` folder |
| audience | one resource server, the `aud` of its tokens (RFC 9068, RFC 8707) |
| role | what a caller may do on one audience; may include other roles |
| client | an OAuth 2.0 client (RFC 6749), described with RFC 7591 metadata |
| claim | a value in the token beyond RFC 9068, declared by the universe |
| profile | where one provider puts what the standard expects |
| target | something the generator renders: a provider setup or a binding |

**MUST**, **SHOULD** and **MAY** are read as RFC 2119 and RFC 8174 say.

## Standing on

| Standard | Taken for |
| --- | --- |
| RFC 7519 | the JWT |
| RFC 9068 | the access token profile, its required claims and `roles` |
| RFC 7643 | the meaning of `roles`, `groups`, `entitlements` |
| RFC 7591 | the client metadata, its field names as they are |
| RFC 8707 | asking a token for one audience |
| RFC 9700 | PKCE for every client acting for a user |
| JSON Schema 2020-12 | [schemas/](./schemas) |

## Out of scope

- **Authorization policy**: what a role allows in a given request stays in the
  service, or in a policy engine (Cedar, OPA, the AuthZEN API). The standard
  stops at "this caller holds these roles on this audience".
- **Users**: who holds which role is the provider's data, never a file here.
  Only the role a new user receives, `default_role`, is declared.
- **Secrets**: no secret, key or certificate is ever declared.
