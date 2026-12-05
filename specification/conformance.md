---
up: "[Symbolon](./README.md)"
---

# Conformance

Three things can be conformant, and each has one test.

| What | Is conformant when |
| --- | --- |
| a declaration | every file validates against its schema, and every name it uses is declared |
| a token | normalized by its provider's profile, it validates against its audience's schema |
| a provider | for every client and audience it may ask for, its token is conformant |

## The provider test

The test that makes a provider cattle:

1. Render the provider's target from the declaration and apply it.
2. For each client and each audience it may ask for, fetch a token.
3. Normalize it with the provider's profile, validate it against
   `schema/<aud>.access-token.schema.json`.
4. Check its `roles` against the client's grant, or the `default_role` for a
   user.

Replacing a provider is running the same test against the new one.

## Today

- The reference generator validates declarations (`symbolon check`).
- Its tests hold every mock token of every example to its audience's schema.
- The live provider test, against Keycloak and the mock in containers, is the
  next iteration.

## Open questions

- **[A]** A machine client of an audience that `reads` a claim: where does its
  value come from? A service-account attribute in Keycloak, a host value in
  OpenIddict; the declaration does not say yet.
- **[B]** `groups` and `entitlements` (RFC 7643) are left out of 0.1: is a role
  enough for every audience met so far?
- **[C]** Authoring: JSON Schema by hand today; TypeSpec could produce the
  schemas and the bindings' types from one source.
- **[D]** Listing users without a provider's admin API: SCIM (RFC 7644).
- **[E]** A role granted to a group in the provider rather than to a user: in
  scope, or the provider's business?
