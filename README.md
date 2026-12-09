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
Mermaid diagrams are required wherever the analyzed evidence supports them:
architecture, components, classes/domain, key interaction sequences, entity
relationships, and state lifecycles. The skill validates that supported diagrams
are present and evidence-linked; it must explain any omitted diagram type.
Diagrams render natively on GitHub and use structure and edge labels, not colors.

### Install in a project

To share a specific version with a team, install the skill at project scope
instead:

```bash
gh skill install mSchicksal/docthis docthis --scope project --allow-hidden-dirs
```

This stores the skill in the repository's `.github/skills` directory, where it
can be reviewed and versioned with the project.

### Update the skill

#### As a user

`gh skill update` may report `no skills found` for this skill, because it lives
in the hidden `.github/skills/` directory and update discovery does not scan
hidden directories (verified with GitHub CLI 2.106.1). Reinstall it instead.
`--force` overwrites local edits to the installed files:

```bash
gh skill install mSchicksal/docthis docthis --scope user --allow-hidden-dirs --force
```

For a project-scoped install, use `--scope project` and run the command from the
repository root.

To keep a team on a known version, pin the install to a tag or commit. Use a
tag that exists in the repository, for example `v1.0.0` once it is published:

```bash
gh skill install mSchicksal/docthis docthis --scope project --allow-hidden-dirs --pin v1.0.0
```

#### As a maintainer

1. Edit `.github/skills/docthis/SKILL.md` and keep the `name` and `description`
   frontmatter current. The description is what Copilot uses to decide when to
   load the skill.
2. Test the local version before publishing. The local install is named
   `docthis-local`, which is the frontmatter `name`, so it does not overwrite your
   user install of `docthis`:

   ```bash
   gh skill install ./.github/skills/docthis docthis-local --from-local --allow-hidden-dirs --dir /tmp/docthis-skill-test --force
   ```

   Open the installed `SKILL.md` and check it, then remove the temporary directory.
3. Commit and push to the default branch. Installs read from the remote, so
   unpushed changes are not visible to users.
4. Tag releases (for example `v1.1.0`) so teams can pin with `--pin`.
5. Ask users to reinstall with `--force`, as shown above.
