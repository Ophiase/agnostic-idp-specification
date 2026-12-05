# Microsoft Entra ID

> [!WARNING]
> Experimental, untested. The Terraform below is rendered and passes
> `terraform validate` against the `azuread` provider, but it has never been
> applied to a tenant, and no token it yields has been checked.

`agnids build <identity> --target entra-id` writes `providers/entra-id/main.tf.json`,
for the `hashicorp/azuread` provider 3.x.

| Declaration | Rendered |
| --- | --- |
| audience | an application with the URI `api://<audience>`, its service principal, a delegated `access` scope |
| role | an app role, its id derived from the names so a re-render keeps it |
| client, user-facing | an application with SPA or web redirect URIs, asking each audience's `access` scope |
| client, itself | an application and its service principal, assigned its declared app roles |

The output `<client>_client_id` gives the id Entra assigned to each client.

## The token, against the standard

| Claim | Standard | Entra ID, version 2 tokens |
| --- | --- | --- |
| `aud` | `loans-api` | the API application's client id, a GUID |
| `client_id` | the client | `azp`, the client application's id |
| `roles` | the granted roles | ✅ `roles`, the assigned app roles |
| `includes` | expanded by the provider or the service | not expanded: the binding expands |
| declared claims | `branch_id` | not rendered: a directory extension and an optional claim |

## Left to the operator

- Client secrets and certificates: none is ever declared.
- Which users and groups hold which app role: a user is the provider's data.
  `default_role` has no Entra equivalent.
- Admin consent for the delegated `access` scopes.

## Next

A profile for Entra ID, which would need the profile schema to say where `aud`
and `client_id` live, then a live test against a tenant.
