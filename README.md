# DocThis

DocThis is an Agent Skill that analyzes one or more GitHub repositories and
generates a single interactive HTML document covering:

- Business purpose and use cases
- Business rules and domain lifecycles
- Architecture and repository integrations
- Mermaid architecture, sequence, and state diagrams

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

DocThis produces a single `.html` file that can be opened in any browser.
Mermaid is loaded from a CDN, so the generated diagrams require Internet
access.

Generated reports can be checked with the bundled validator:

```bash
python3 .github/skills/docthis/scripts/validate_report.py docthis-documentation.html
```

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
