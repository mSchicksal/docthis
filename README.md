# DocThis

DocThis is an Agent Skill that analyzes one or more GitHub repositories and
generates a `PROJECT_CONTEXT.md` document covering:

- Business purpose, actors, and use cases
- Domain model, business rules, and lifecycles
- Technology stack, project assembly, and CI/CD
- Architecture, inter-repository protocols, and data ownership
- A typed knowledge graph (components, microservices, endpoints, tables, business
  rules, ADRs, concepts) with evidence nodes and stable IDs for every document
  section and block

It is a declarative skill, not a standalone application. It has no runtime
dependencies. The skill definition is [`SKILL.md`](.github/skills/docthis/SKILL.md).

## Get started

### Install for your user

The recommended installation works on macOS and Windows through GitHub CLI.
Requires [GitHub CLI 2.90.0+](https://cli.github.com/) and GitHub Copilot with
Agent Skills support.

Preview the skill before installing it:

```bash
gh skill preview mSchicksal/docthis docthis --allow-hidden-dirs
```

Install it for all your projects:

```bash
gh skill install mSchicksal/docthis docthis --scope user --allow-hidden-dirs
```

Restart or reload VS Code if the skill is not detected immediately.

### Use the skill

Ask Copilot to analyze one or more repositories and optionally provide a focus
area:

```text
Use the docthis skill to analyze:
- https://github.com/org/repo-auth
- https://github.com/org/repo-orders

Focus on payment processing and order cancellation.
```

DocThis writes `PROJECT_CONTEXT.md` in English, rendered from a knowledge graph in
`.docthis/graph/`:

- `nodes.jsonl`: knowledge and evidence nodes.
- `edges.jsonl`: typed edges such as `DEPENDS_ON`, `DEFINES_RULE`,
  `DOCUMENTED_IN`, `SUPERSEDES`, and `REFERENCES`.
- `index.json`: last indexed commit and file hashes for incremental runs.

Each section and block has a stable ID such as `docs/auth.md#jwt-refresh`.
Mermaid diagrams are generated from the graph and render natively on GitHub.

### Install in a project

To share a specific version with a team, install the skill at project scope
instead:

```bash
gh skill install mSchicksal/docthis docthis --scope project --allow-hidden-dirs
```

This stores the skill in the repository's `.github/skills` directory, where it
can be reviewed and versioned with the project.

### Update

```bash
gh skill update docthis
```
