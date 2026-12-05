# Projects

`.agents/local/projects.yaml`, gitignored, lists the projects this one may
reach. It may also name routers: other YAML files of the same shape.

```yaml
routers:
  host: ~/routers/root.yaml
  tools: ~/routers/projects.yaml#tooling
projects:
  sibling:
    path: ~/src/sibling
    consent: granted
    why: what an agent may learn there
```

- An entry with `routers`, `projects` or `children` is a router; any other
  entry with a `path` is a project.
- A string is a file, relative to the one naming it; `#a.b` takes a branch.

## Reading it

`just agent::projects [tags]` prints the reachable projects flat. A tag is a
router name, a dotted path or a language; none means all. Without the
recipe, follow the routers by hand.

The recipe is `projects.just`, in `.agents/local/` by default or in
`.agents/` if tracked, never both; `agent.just` imports either:

```just
import? ".agents/projects.just"
import? ".agents/local/projects.just"
```

The local file may be one line, `import "~/path/to/router/projects.just"`,
to reuse a router's copy.
