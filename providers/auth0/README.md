# Auth0

> [!WARNING]
> Experimental, untested. The Terraform below is rendered and passes
> `terraform validate` against the `auth0` provider, but it has never been
> applied to a tenant, and no token it yields has been checked.

`agnids build <identity> --target auth0` writes
`providers/auth0/main.tf.json`, for the `auth0/auth0` provider 1.x.

| Declaration | Rendered |
| --- | --- |
| audience | an API whose identifier is the audience, with the RFC 9068 token dialect and RBAC |
| role | a permission of the API, and an Auth0 role `<audience>:<role>` |
| `includes` | the Auth0 role holds the permissions of every role it includes |
| client | an application: SPA, regular web or machine to machine |
| client, itself | a client grant on each audience, its declared roles as scopes |

The output `<client>_client_id` gives the id Auth0 assigned to each client.

## The token, against the standard

| Claim | Standard | Auth0, `rfc9068_profile_authz` |
| --- | --- | --- |
| `aud` | `loans-api` | ✅ the API identifier |
| `client_id` | the client | ✅, with the id Auth0 assigned |
| `roles` | the granted roles | absent: the role names are in `permissions` |
| declared claims | `branch_id` | not rendered: a post-login Action |

## Left to the operator

- Client secrets, and the keys of `private_key_jwt` clients.
- Which users hold which Auth0 role; `default_role` needs an Action.
- An Action that copies `permissions` into `roles`, until a profile reads
  `permissions` directly.

## Next

An Auth0 profile reading `roles` from `permissions`, then a live test against
a tenant.
