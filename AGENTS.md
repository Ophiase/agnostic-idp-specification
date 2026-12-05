# AGENTS.md

Instructions for any coding agent in this repository. Claude Code reads them
through `.claude/CLAUDE.md`.

## What this project is

The Agnostic IdP Specification (agnids), an open standard for declaring what
a universe of services needs from any identity provider (audiences, roles,
clients, claims), and its reference generator: from one declaration, a
provider's setup (Keycloak, a mock, OpenIddict) and the code a service
imports (Python, TypeScript, C#, Rust).

## Language

English everywhere: code, comments, markdown, commits. The author may write to
you in French; answer in French, write files in English.

## Neutral by construction

The standard is meant to be adopted by vendors and teams who owe nothing to
its authors. A tracked file therefore names:

- no person, no employer, no client, no professional project;
- no other project of its contributors;
- no vendor but as a target or a profile (Keycloak, OpenIddict, …).

Examples use neutral domains (a library, `example.org`). Plans and context
that are not neutral live in `docs/local/` and `.agents/local/`, both
gitignored; never quote them in a tracked file or a commit.

## Toolchain

- Python 3.14, managed by `uv` as a workspace with one member, `generator/`.
  Never `pip install`.
- `just install`, then `just validate`, `just build`, `just bindings`.
- `just lint` is `ruff check`, `ruff format --check` and `ty check`;
  `just precommit` fixes what it can.
- `just agent gate` is the one command to declare work done: `just check`
  (lint, tests, the example, markdown) then `just guards`.
- `just agent diagrams` renders the Mermaid diagrams and checks their width;
  it downloads mermaid-cli, so it runs on demand only.

## Layout

- [specification/](specification/README.md): the standard. Its pages are short, linked in
  reading order, and normative words follow RFC 2119.
- [specification/schemas/](specification/schemas): the JSON Schemas, linked into the generator
  package: change them here, never in a copy.
- [examples/](examples): declarations the tests hold to the standard.
- [generator/](generator/README.md): `model/`, `reading/` and `targets/`,
  the providers and the bindings among them.
- [bindings/](bindings/README.md): per language, what the generated code
  offers and how a service uses it.

A change to the declaration's shape touches, in order: the schema, the spec
page, the model and reader, every target that reads it, the example, the
changelog.

## Typing

Strong by default, in the generator and in what it generates:

- a name is a `NewType`, never a bare `str`; a closed set of values is a
  `StrEnum`;
- a file is read through a frozen pydantic document with `extra="forbid"`,
  never indexed as a dict;
- the generated code names roles as enum members and the token as a typed,
  read-only structure, and `just bindings` type-checks or compiles it.

## Rules and checks

- [.agents/portable/rules/python.md](.agents/portable/rules/python.md) and
  [.agents/rules/python.md](.agents/rules/python.md): the Python shape.
- [.agents/portable/rules/comments.md](.agents/portable/rules/comments.md): a
  comment is a claim.
- [.agents/rules/layout.md](.agents/rules/layout.md): seven entries per
  folder, two hundred lines per file.
- [.agents/rules/config-format.md](.agents/rules/config-format.md): block
  YAML, one JSON key per line.
- [.agents/rules/diagrams.md](.agents/rules/diagrams.md): how a README
  diagram is drawn.

`.agents/portable/` is copied as is and stays project-agnostic. Project rules
and checks go to `.agents/rules/` and `.agents/checks/`;
`.agents/checks/run.sh <check> <file>...` runs one, `just guards` all of them
over the changed files.

The canon is [.agents/kanon.md](.agents/kanon.md); the `<>` in the README is
its sign.

## Never

- A network call the person did not ask for.
- A name the [neutral rule](#neutral-by-construction) forbids, in a tracked
  file or a commit.
- A secret, a key or a real user in a declaration, an example or a test.
- Commit or push without being asked.
