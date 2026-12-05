# Amazon Cognito

> [!WARNING]
> Experimental, untested. The Terraform below is rendered and passes
> `terraform validate` against the `aws` provider, but it has never been
> applied to an account, and no token it yields has been checked.

`agnids build <identity> --target cognito` writes
`providers/cognito/main.tf.json`, for the `hashicorp/aws` provider 6.x. It
asks one variable, `cognito_domain_prefix`; the region comes from the AWS
environment.

| Declaration | Rendered |
| --- | --- |
| universe | a user pool and its hosted domain |
| audience | a resource server whose identifier is the audience, one scope per role |
| role | a scope `<audience>/<role>`, and a user group `<audience>:<role>` |
| client, user-facing | an app client with the code flow and its redirect URIs |
| client, itself | an app client with client credentials, its declared roles as scopes |

The output `<client>_client_id` gives the id Cognito assigned to each client.

## The token, against the standard

| Claim | Standard | Cognito access token |
| --- | --- | --- |
| `aud` | `loans-api` | absent |
| `client_id` | the client | ✅, with the id Cognito assigned |
| `roles` | the granted roles | absent: `scope` holds `loans-api/auditor`, `cognito:groups` holds `loans-api:librarian` |
| `includes` | expanded by the provider or the service | not expanded: the binding expands |
| declared claims | `branch_id` | not rendered: a custom attribute |

A pre token generation Lambda, version 2, can write `aud`, `roles` and the
declared claims. It is not rendered: it is code the account runs.

## Left to the operator

- The Lambda above, until the standard has a profile Cognito can follow.
- Which users belong to which group; `default_role` has no equivalent.
- A Cognito app client takes the code flow or client credentials, never both:
  a declared client that does both is rendered as user-facing.

## Next

Decide whether the generator renders the Lambda, or the standard reads
Cognito through a profile, then a live test against an account.
