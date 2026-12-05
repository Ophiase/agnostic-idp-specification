[group("context")]
[doc("The projects this one may reach, flat, through any router: just agent::projects [tags]")]
[script("uv", "run", "--quiet", "--no-project", "--with", "pyyaml", "python")]
projects *tags:
    import sys
    from pathlib import Path

    import yaml

    wanted = set("{{ tags }}".split()) or {"all"}


    def children(node):
        for key in ("routers", "projects", "children"):
            yield from (node.get(key) or {}).items()


    def resolve(base, value):
        if not isinstance(value, str):
            return base, value
        target, _, selector = value.partition("#")
        path = base.parent / Path(target).expanduser()
        node = yaml.safe_load(path.read_text())
        for segment in filter(None, selector.split(".")):
            found = dict(children(node))
            if segment not in found:
                sys.exit(f"{value}: no {segment}")
            path, node = resolve(path, found[segment])
        return path, node


    def walk(base, node, trail):
        for name, value in children(node):
            child_base, child = resolve(base, value)
            if "path" in child and not any(key in child for key in ("routers", "projects", "children")):
                yield name, trail, child
            else:
                yield from walk(child_base, child, (*trail, name))


    def tags_of(trail, project):
        prefixes = {".".join(trail[: depth + 1]) for depth in range(len(trail))}
        return set(trail) | prefixes | set(project.get("languages", ()))


    def catalog(start):
        for folder in (start, *start.parents):
            if (folder / ".agents/local/projects.yaml").exists():
                return folder / ".agents/local/projects.yaml"
        sys.exit(f"no .agents/local/projects.yaml above {start}")


    root = catalog(Path("{{ justfile_directory() }}"))
    found = tuple(walk(root, yaml.safe_load(root.read_text()) or {}, ()))
    known = set().union(*(tags_of(trail, project) for _, trail, project in found)) | {"all"}
    if wanted - known:
        sys.exit(f"unknown tags: {' '.join(sorted(wanted - known))}\nknown: {' '.join(sorted(known))}")
    flat = {
        name: {"router": ".".join(trail), **project} if trail else project
        for name, trail, project in found
        if "all" in wanted or tags_of(trail, project) & wanted
    }
    print(yaml.safe_dump(flat, sort_keys=False, allow_unicode=True), end="")
