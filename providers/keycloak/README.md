# Keycloak

> [!WARNING]
> Work in progress. How a rendered realm should be applied, and what it may
> overwrite or delete, is still open: these questions need to be settled with
> the engineers who run Keycloak in production.

`agnids build <identity> --target keycloak` writes `providers/keycloak/realm.json`:
**one realm**, named after `name` in `universe.yaml`. No other realm, `master`
included, is ever in it.

## Example

The library universe declares `auditor` on `loans-api`, and the overdue
notifier holds it:

```yaml
# identity/audiences/loans-api.yaml
roles:
  auditor:
    can: Read every loan of the branch, change nothing
```

The rendered realm `library` then holds a client role `auditor` on the
client `loans-api`, granted to the service account of `overdue-notifier`.

**Case A.** An administrator deletes `auditor` in the console, then the
pipeline applies `realm.json` again.

**Case B.** A team removes `auditor` from `loans-api.yaml`, then the pipeline
applies the new `realm.json`.

| Applied with | Case A | Case B |
| --- | --- | --- |
| `kc.sh import --file realm.json` (`--override true`, the default) | the realm is dropped and recreated: `auditor` is back, but **every user, role assignment, session and client secret is lost** | same loss; `auditor` is gone |
| `kc.sh start --import-realm` | nothing: an existing realm is skipped | nothing |
| Admin API partial import, `OVERWRITE` | `auditor` is recreated, but the users who held it no longer do | `auditor` stays on the server, unused |
| keycloak-config-cli | `auditor` is recreated, given back to the service account; users who held it no longer do | `auditor` is deleted, with its assignments |

- Deleting a role in Keycloak deletes its assignments: recreating it brings
  the role back, never who held it.
- The partial import skips client scopes, so it cannot apply this file on its
  own.
- A token issued before the change keeps `auditor` until it expires; a
  service on the new binding drops it, since expansion ignores an undeclared
  role.

## Open questions

- Which tool the standard recommends, and whether the generator should render
  for it rather than for `kc.sh import`.
- What happens to a client, a role or a mapper created by hand in a managed
  realm: kept, reported, or deleted.
- How client secrets survive a re-apply, given none is ever declared.
- Whether a realm may be shared by several universes, or belongs to one.

The behaviour above is that of Keycloak 25 and keycloak-config-cli with its
remote state on. Against Keycloak 26.4, a partial import was seen to leave a
deleted client scope deleted; the rest is still to be checked live.

What the realm issues once imported is held by the
[end-to-end test](../../e2e/README.md): `just e2e keycloak run`.
