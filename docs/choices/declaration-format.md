# Why the declaration is in YAML

The declaration is data, not a program: a list of audiences, roles, clients
and claims. Its meaning lives in the [JSON Schemas](../../specification/schemas);
YAML is only the surface an engineer types. Another surface can be added
without changing the standard, as long as it maps onto the same schemas.

## Criteria

| Criterion | Why it matters here |
| --- | --- |
| Written by an application engineer | ten lines per API, without learning a tool |
| Comments | a role's intent, a client's owner |
| Editor validation and completion | mistakes caught while typing, not in CI |
| Read by any language | a vendor parses it in its own stack |
| Short reviews | a pull request on a role is a two-line diff |
| No logic | what a declaration says must not depend on running it |
| Familiar to ops | the people who run the provider read it too |

## Candidates

| | YAML | JSON | TOML | TypeScript | TypeSpec | CUE, Pkl | HCL |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Written by an app engineer | ✅ | ⚠️ noisy | ✅ | ✅ | ⚠️ a language to learn | ⚠️ a language to learn | ✅ |
| Comments | ✅ | ❌ | ✅ | ✅ | ✅ | ✅ | ✅ |
| Editor validation | ✅ JSON Schema | ✅ JSON Schema | ⚠️ through `taplo` | ✅ the compiler | ✅ the compiler | ✅ built in | ⚠️ |
| Read by any language | ✅ | ✅ | ✅ | ❌ needs Node to run it | ❌ needs its compiler | ❌ needs its tool | ⚠️ Go first |
| Short reviews | ✅ | ⚠️ braces and commas | ✅ | ✅ | ✅ | ✅ | ✅ |
| No logic | ✅ | ✅ | ✅ | ❌ it is code | ✅ | ⚠️ constraints, functions | ⚠️ expressions |
| Familiar to ops | ✅ Kubernetes, CI | ✅ | ⚠️ | ⚠️ | ❌ | ❌ | ✅ Terraform |

## What YAML costs

- **Implicit types**: `no` reads as `false`, `0.1` as a number. The schemas
  type every field, which is why the version is written `"0.1"`.
- **Indentation** carries the structure: a misplaced role becomes another
  role's field. The schema's `additionalProperties: false` reports it.

## What could change

- **JSON** costs nothing to accept: a JSON document is already valid YAML.
- **TOML** is the next candidate if the declaration stays shallow; a map of
  roles is a `[roles.librarian]` table.
- **TypeScript or TypeSpec** would be a front end that emits the YAML, never
  the format vendors read.

The format is young like the rest of the project: switching surface, while
the schemas stay, is a converter and a find-and-replace on the examples.
