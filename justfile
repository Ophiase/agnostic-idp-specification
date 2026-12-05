mod agent

[doc("Run every provider in a container and hold its tokens to the declaration; needs Docker")]
mod e2e

example := "examples/library/identity"
rendered := "build/library"

default:
    @just --list --list-submodules

[group("install")]
[doc("Create the uv environment: the generator and its dev tools")]
install:
    uv sync

[group("standard")]
[doc("Validate identity folders against the standard: just validate examples/library/identity")]
validate *folders=example:
    uv run agnids check {{ folders }}

[group("standard")]
[doc("Render every target of identity folders into build/<universe>/")]
build *folders=example:
    uv run agnids build {{ folders }} --out build

[group("standard")]
[doc("Render the example and compile every binding the machine has a toolchain for")]
[script("bash")]
bindings: build
    set -euo pipefail
    out=$(mktemp -d)
    trap 'rm -rf "$out"' EXIT
    uv run ruff check --no-respect-gitignore {{ rendered }}/bindings/python
    uv run ruff format --check --no-respect-gitignore {{ rendered }}/bindings/python
    uv run ty check {{ rendered }}/bindings/python
    if command -v rustc >/dev/null; then rustc --edition 2021 --crate-type lib {{ rendered }}/bindings/rust/library_identity.rs -o "$out/lib.rlib"; fi
    if command -v go >/dev/null; then
        cp {{ rendered }}/bindings/go/library_identity.go "$out/" && (cd "$out" && go mod init probe 2>/dev/null && go vet ./... && test -z "$(gofmt -l .)")
    fi
    if command -v javac >/dev/null; then javac -Xlint:all -Werror -d "$out" {{ rendered }}/bindings/java/LibraryIdentity.java; fi
    if command -v node >/dev/null; then node --experimental-strip-types --no-warnings --check {{ rendered }}/bindings/typescript/library-identity.ts; fi
    if command -v dotnet >/dev/null; then
        dotnet new classlib -o "$out/probe" >/dev/null && rm "$out/probe/Class1.cs"
        cp {{ rendered }}/bindings/csharp/LibraryIdentity.cs "$out/probe/"
        dotnet build "$out/probe" -nologo -v q
    fi

[group("standard")]
[doc("Render the example's Python binding into its service")]
service-binding:
    just --justfile examples/library/service/justfile binding

[group("standard")]
[doc("Check the rendered Terraform against each provider's schema; downloads the providers, applies nothing")]
[script("bash")]
terraform: build
    set -euo pipefail
    for provider in entra-id auth0 cognito; do
        terraform -chdir="{{ rendered }}/providers/$provider" init -backend=false -input=false >/dev/null
        terraform -chdir="{{ rendered }}/providers/$provider" validate
    done

[group("dev")]
[doc("Rewrite the code with ruff, then type-check it with ty")]
precommit: service-binding
    uv run ruff check . --fix
    uv run ruff format .
    uv run ty check generator examples/library/service e2e

[group("dev")]
[doc("Report style and typing defects without changing the code")]
lint: service-binding
    uv run ruff check .
    uv run ruff format --check .
    uv run ty check generator examples/library/service e2e

[group("dev")]
[doc("Run the generator's tests")]
test: service-binding
    uv run pytest

[group("dev")]
[doc("Check the markdown of the repository")]
rumdl:
    rumdl check .

[group("dev")]
[doc("Everything that must pass before declaring work done")]
check: lint test validate bindings rumdl

[group("dev")]
[doc("Run the project's and the portable checks over every changed file")]
[script("bash")]
guards:
    status=0
    for check in markdown french comment-slop no-suppression no-module-docstring one-class no-protocol callable-alias hardcoded-url portable folder-size yaml-extension config-format file-length version; do
        just _guard "$check" || status=1
    done
    exit $status

_guard check:
    @.agents/portable/checks/changed-files.sh | xargs -r -d '\n' .agents/checks/run.sh {{ check }}
