set positional-arguments := true

import ".agents/portable/just/harness.just"
import? ".agents/projects.just"
import? ".agents/local/projects.just"

[group("docs")]
[doc("Render the Mermaid diagrams of the READMEs into build/diagrams and check their width; downloads mermaid-cli")]
diagrams *files:
    .agents/checks/diagrams.sh {{ if files == "" { "README.md generator/README.md" } else { files } }}
