# Generator

The reference implementation of the [connectors](../specification/connectors.md): it
reads one or several `identity/` folders and renders every target.

```sh
uv run agnids check examples/library/identity
uv run agnids targets
uv run agnids build examples/library/identity            # into build/library/
uv run agnids build a/identity b/identity --target keycloak
```

```mermaid
graph LR
    subgraph reading ["`**reading/**`"]
        folder["UniverseFolder:<br/>schemas, documents"] --> consistency["Consistency:<br/>every name declared"]
    end
    subgraph model ["`**model/**`"]
        declaration["Declaration:<br/>audiences, clients, claims"]
    end
    subgraph targets ["`**targets/**: providers/, bindings/`"]
        direction TB
        providers["TokenSchema, KeycloakRealm,<br/>MockOAuth2, OpenIddictSeed"]
        bindings["PythonBinding, TypeScriptBinding,<br/>CSharpBinding, RustBinding"]
        providers ~~~ bindings
    end
    files[("build/&lt;universe&gt;/<br/>schemas/, providers/, bindings/")]
    reading -->|Declaration| model
    model -->|Target.render| targets
    targets -->|RenderedFile| files
    classDef library fill:#00838f,stroke:#005662,color:#ffffff
    classDef artifact fill:#b8732a,stroke:#7f4e1a,color:#ffffff
    class folder,consistency,declaration,providers,bindings library
    class files artifact
    style reading fill:none,stroke:#005662,stroke-dasharray:4 3
    style model fill:none,stroke:#005662,stroke-dasharray:4 3
    style targets fill:none,stroke:#005662,stroke-dasharray:4 3
```

- A target is a `Provider` or a `Binding` with a name, written to
  `providers/<name>/` or `bindings/<name>/`; `TokenSchema` writes
  `schemas/`. [catalog.py](src/agnids/targets/catalog.py) lists them.
- Typed end to end: every name is a `NewType` (`AudienceName`, `RoleName`,
  `ClientId`…), every closed value a `StrEnum`, every file read through a
  frozen pydantic document, every output a `JsonValue`.
- The schemas are [specification/schemas](../specification/schemas), linked into the package, so
  the generator and the standard cannot drift.
