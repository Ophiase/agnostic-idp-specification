root := source_directory() / ".."
tests := source_directory() / "tests"

export E2E_SERVER := "http://localhost:" + E2E_PORT
export E2E_SERVICE_PORT := "8000"
export E2E_SERVICE := "http://localhost:" + E2E_SERVICE_PORT
export E2E_IDENTITY := root / "examples/library/identity"

[doc("Render the example, then start the provider with its configuration and the loans service")]
up:
    just --justfile {{ root }}/justfile build >/dev/null
    just --justfile {{ root }}/justfile service-binding >/dev/null
    docker compose -f compose.yaml -f ../../service/compose.yaml up --detach --build --quiet-build

[doc("Hold every token the running provider issues to the declaration, then to the service")]
test:
    uv run pytest -o pythonpath={{ tests }} {{ tests }}

[doc("Stop the provider and the service, and drop their data")]
down:
    docker compose -f compose.yaml -f ../../service/compose.yaml down --volumes --timeout 1

[doc("Start, test, stop")]
[script("bash")]
run: up
    trap 'just down >/dev/null 2>&1' EXIT
    just test
