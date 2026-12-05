# Rust binding

`symbolon build <identity> --target rust` writes `<universe>_identity.rs`:
one module per audience, no dependency; the `Claims` structs derive
`serde::Deserialize` under a `serde` feature.

```rust
mod library_identity;
use library_identity::loans_api::{self, Role};

let roles = loans_api::expand(token.roles.iter().map(String::as_str));
if !roles.contains(&Role::Librarian) { return Err(Forbidden); }
```
