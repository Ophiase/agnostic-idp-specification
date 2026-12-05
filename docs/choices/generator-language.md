# Why the generator is in Python

The project had to start somewhere. Python was the fastest way to get a
working generator while the shape of the declaration was still moving. It is
not a commitment: the standard is the [specification](../../specification/README.md)
and its schemas, and the generator is only its reference implementation.
Another implementation is conformant if it renders the same meaning
([connectors](../../specification/connectors.md)).

## Criteria

| Criterion | Why it matters here |
| --- | --- |
| Iteration speed | the declaration changes every week at this stage |
| JSON Schema and YAML libraries | the generator validates before it renders |
| Strong typing | names, roles and claims must never be a bare string |
| Readable by the identity world | IAM and platform engineers should be able to read the reference |
| Distribution | a CI job should run it without setting up a runtime |
| Embedding | a provider could run it inside its own product |

## Candidates

| | Python | Rust | Go | TypeScript | Java or Kotlin |
| --- | --- | --- | --- | --- | --- |
| Iteration speed | ✅ fastest | ⚠️ slower while the shape moves | ✅ | ✅ | ⚠️ |
| JSON Schema, YAML | ✅ `jsonschema`, `pydantic` | ✅ `jsonschema`, `serde` | ⚠️ fewer choices | ✅ `ajv`, native JSON | ✅ |
| Strong typing | ⚠️ checked by `ty`, not by the runtime | ✅ exhaustive enums, no `null` | ⚠️ no sum types | ⚠️ erased at runtime | ✅ |
| Read by IAM engineers | ✅ | ⚠️ | ✅ ops culture | ✅ | ✅ Keycloak is Java |
| Distribution | ⚠️ `uvx agnids`, one line in a CI with `uv` | ✅ one static binary | ✅ one static binary | ⚠️ needs Node, `npx` | ❌ needs a JVM |
| Embedding in a provider | ❌ | ✅ through FFI or WebAssembly | ⚠️ | ⚠️ | ✅ a Keycloak extension |

## When to change

- **Distribution becomes the pain**, a CI image that must stay small, a
  `brew install`: Rust or Go, one static binary.
- **A provider wants to embed it**, Keycloak validating a declaration on
  import: Java, or Rust compiled to WebAssembly.
- **The shape settles**: the cost that kept Rust out, iterating on types
  that change every week, is gone.

A rewrite stays cheap while the generator is small and its expected output is
pinned by the [examples](../../examples) and the tests: they say what to
render, whatever the language that renders it.
