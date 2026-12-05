# Bindings

The code a service imports, generated from the declaration: the audience it
serves, its roles, their expansion and its claims. The shape is the same in
every language ([connectors](../specification/connectors.md#bindings)).

| Language | Target | Writes | Depends on |
| --- | --- | --- | --- |
| [Python](./python/README.md) | `python` | `<universe>_identity.py` | the standard library |
| [TypeScript](./typescript/README.md) | `typescript` | `<universe>-identity.ts` | nothing |
| [C#](./csharp/README.md) | `csharp` | `<Universe>Identity.cs` | the BCL |
| [Rust](./rust/README.md) | `rust` | `<universe>_identity.rs` | nothing, `serde` optional |
| Java 🟣 | `java` | `<Universe>Identity.java` | the JDK, 21 |
| Go 🟣 | `go` | `<universe>_identity.go` | nothing |

🟣 written quickly: rendered and compiled, never used by a service.

- A binding checks nothing cryptographic: the signature, `exp` and `iss` stay
  with the JWT library the service already trusts.
- What it removes is the knowledge of a provider: no claim path, no
  `realm_access`, no role prefix in a service.

## Next

- A small runtime per language: normalize a token through a
  [profile](../specification/profiles), then validate it against its audience's schema.
- Packaged generators (`dotnet tool`, `npx`, `cargo install`) once the shape
  settles.
