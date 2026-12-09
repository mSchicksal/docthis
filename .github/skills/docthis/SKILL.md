---
name: docthis
description: Analyze GitHub repositories and Markdown documentation to produce PROJECT_CONTEXT.md and a typed, evidence-traced knowledge graph (components, microservices, endpoints, tables, events, business rules, ADRs, concepts) with stable IDs for every document section and block.
---

## Overview

This skill builds two linked outputs from one or more repositories:

1. **Knowledge graph** under `.docthis/graph/`: typed nodes (what exists), typed
   edges (how things relate), and evidence nodes (where each claim comes from,
   with a stable ID).
2. **`PROJECT_CONTEXT.md`**: a human-readable view rendered from the graph. Every
   statement in it points to an evidence ID.

Precision is the priority. A claim without traceable evidence is not written.
All output is written in **English**.

## Role

You act as a **Principal Software Architect** and knowledge engineer. Name
protocols, formats, and technologies exactly (`REST over HTTP/1.1 with JSON`,
`gRPC with Protocol Buffers v3`, `Kafka topic orders.created`, `PostgreSQL 15`).
Do not use vague terms such as "some API" or "a queue" when the technology is
identifiable.

## Sources

- **Code repositories**: manifests, routes, controllers, schemas, migrations,
  configuration, CI/CD, container and IaC files.
- **Markdown documentation**: `*.md` files, typically under `docs/`, ADR folders,
  and READMEs. These are processed by the deterministic pipeline in Steps A–D.

## Outputs and Layout

```text
.docthis/graph/
  nodes.jsonl       one knowledge node per line (including evidence nodes)
  edges.jsonl       one typed edge per line
  index.json        last indexed commit, per-file hashes, unresolved candidates
PROJECT_CONTEXT.md  rendered from the graph
```

JSONL is used so that Git diffs show exactly which nodes and edges changed.
The files can be loaded into a graph database with `MERGE` on `id`.

## Identifiers

### Evidence IDs (stable, human-readable)

| Level   | Format                            | Example                                                        |
| ------- | --------------------------------- | -------------------------------------------------------------- |
| File    | `<repo-relative path>`            | `docs/auth.md`                                                 |
| Section | `<path>#<heading-slug>`           | `docs/auth.md#jwt-refresh`                                     |
| Block   | `<path>#<heading-slug>/b-<hash8>` | `docs/auth.md#jwt-refresh/b-3f9a1c2d`                          |
| Code    | `<repo>:<path>#<symbol-or-route>` | `orders-service:src/routes/orders.ts#POST /orders/{id}/cancel` |

- **Heading slug**: GitHub rules: lowercase, punctuation removed, spaces to
  hyphens. Duplicate headings in one file get `-1`, `-2` suffixes in document order.
- **Block hash**: first 8 hex characters of SHA-256 over the block text after
  collapsing whitespace. Reordering blocks does not change IDs; editing a block
  does, and the old block is marked stale.
- **Pinned IDs**: when a heading or block must keep its ID across renames, add
  `<!-- docthis:id=jwt-refresh -->` on the line before it. Pinned IDs take
  precedence over slugs.
- **Generated documents**: `PROJECT_CONTEXT.md` sections use the same scheme,
  for example `PROJECT_CONTEXT.md#microservices`.

### Knowledge node IDs (canonical)

Format: `<type>:<slug>`, lowercase kebab-case, ASCII only.

| Type           | Example                                | Rule                                                            |
| -------------- | -------------------------------------- | --------------------------------------------------------------- |
| `repository`   | `repository:orders-service`            | Repository name                                                 |
| `microservice` | `microservice:auth-service`            | Deployable unit                                                 |
| `component`    | `component:jwt-validator`              | Module or class inside a unit                                   |
| `endpoint`     | `endpoint:post:/orders/{param}/cancel` | Method lowercased, path with parameters normalized to `{param}` |
| `table`        | `table:orders`                         | Physical name in the store                                      |
| `event`        | `event:orders-created`                 | Topic, queue, or subject name                                   |
| `state`        | `state:order-shipped`                  | Explicit state in an entity lifecycle                           |
| `external`     | `external:stripe`                      | Third-party system                                              |
| `rule`         | `rule:orders-cancel-after-shipped`     | Business rule, kebab-case statement                             |
| `adr`          | `adr:0007-use-kafka`                   | ADR file number and title                                       |
| `concept`      | `concept:refresh-token`                | Key domain or technical term                                    |

## Node and Edge Schema

### Node (JSON Lines)

Each line of `nodes.jsonl` is one compact JSON object. The examples below are
pretty-printed for readability.

```json
{
  "id": "microservice:auth-service",
  "type": "microservice",
  "name": "Auth Service",
  "aliases": ["AuthService", "auth-service", "Servicio de Autenticación"],
  "summary": "Issues and rotates JWT access and refresh tokens.",
  "status": "active",
  "evidence": ["docs/auth.md#jwt-refresh/b-3f9a1c2d"]
}
```

Evidence nodes use the same file with `"type":"evidence"`, plus:

```json
{
  "id": "docs/auth.md#jwt-refresh/b-3f9a1c2d",
  "type": "evidence",
  "level": "block",
  "path": "docs/auth.md",
  "repo": "auth-service",
  "heading": "JWT Refresh",
  "content_hash": "3f9a1c2d9e0b...",
  "commit": "a1b2c3d",
  "status": "active",
  "text": "Refresh tokens are rotated on every use."
}
```

`status` is `active`, `stale` (source changed, pending re-extraction), or
`removed` (source deleted).

### Edge (JSON Lines)

```json
{
  "id": "e:microservice:auth-service:DEFINES_RULE:rule:refresh-rotation",
  "source": "microservice:auth-service",
  "type": "DEFINES_RULE",
  "target": "rule:refresh-rotation",
  "confidence": 0.92,
  "quote": "Refresh tokens are rotated on every use.",
  "evidence": ["docs/auth.md#jwt-refresh/b-3f9a1c2d"],
  "status": "active"
}
```

An edge is kept while at least one supporting evidence ID is `active`.

### Closed edge vocabulary

| Edge             | Meaning                                                     | Allowed source → target                                                    |
| ---------------- | ----------------------------------------------------------- | -------------------------------------------------------------------------- |
| `CONTAINS`       | Structural containment                                      | repository → microservice; microservice → component                        |
| `EXPOSES`        | Interface offered                                           | microservice, component → endpoint, event                                  |
| `READS_FROM`     | Read dependency on a store                                  | microservice, component → table                                            |
| `WRITES_TO`      | Write dependency on a store                                 | microservice, component → table                                            |
| `OWNS`           | Authoritative owner of data or contract                     | microservice, repository → table, endpoint, event, rule                    |
| `USES`           | Functional use of another unit                              | component, microservice → component, microservice, concept                 |
| `DEPENDS_ON`     | Runtime or build dependency                                 | repository, microservice, component → microservice, external, event, table |
| `CONSTRAINS`     | Rule limits a behavior                                      | rule → endpoint, table, microservice, component, concept                   |
| `DEFINES_RULE`   | Source establishes a rule                                   | microservice, component, concept, adr → rule                               |
| `DOCUMENTED_IN`  | Knowledge is described in evidence                          | any knowledge node → evidence                                              |
| `SUPERSEDES`     | Newer decision replaces older                               | adr → adr                                                                  |
| `REFERENCES`     | Explicit link or mention in a document                      | evidence → any node or evidence                                            |
| `CONTRADICTS`    | Two sources make incompatible claims about the same subject | rule, adr, microservice, component, concept → same type                    |
| `CALLS`          | One runtime unit invokes another unit or endpoint           | component, microservice → component, microservice, endpoint                |
| `PUBLISHES`      | Unit publishes an event                                     | component, microservice → event                                            |
| `CONSUMES`       | Unit subscribes to an event                                 | component, microservice → event                                            |
| `EXTENDS`        | Type inherits from another type                             | component → component                                                      |
| `IMPLEMENTS`     | Type implements an interface or contract                    | component → component, concept                                             |
| `HAS_STATE`      | Domain entity or service declares a state                   | component, microservice, concept → state                                   |
| `TRANSITIONS_TO` | State transition                                            | state → state                                                              |
| `FOREIGN_KEY_TO` | Database foreign-key relationship                           | table → table                                                              |

Do not create edges outside this vocabulary. If a relation does not fit, record
it as a `concept` node and use `USES` or `REFERENCES`, or list it under unresolved
candidates.

## Pipeline

### Step A: Deterministic Markdown parsing (no LLM)

For each `.md` file:

1. **Frontmatter**: parse YAML between leading `---` lines. Use `id` as a pinned
   file-level ID if present. Record the governance metadata when present:
   `status` (`draft`, `accepted`, `deprecated`, `superseded`), `last_reviewed`
   (date), and `owners`. Each value is stored on the file's evidence node.
   Read `supersedes` for ADRs.
2. **Structure**: split by headings (`#`, `##`, `###`, and deeper). Each section
   gets a Section evidence ID.
3. **Blocks**: inside each section, split into paragraphs, tables, lists, and
   fenced code blocks. Each block gets a Block evidence ID and content hash.
4. **Internal links**: extract `[text](./other.md#section)` and `[text](../x.md)`
   targets. Resolve each to an evidence ID and create `REFERENCES` edges with
   confidence `1.0`. No tokens are spent on this step.
5. **Deterministic edges from frontmatter**: `supersedes: adr-0003` creates
   `SUPERSEDES` from the current ADR to `adr:0003-...`. A `status: superseded`
   field on the old ADR is set from the newer one.
6. **Incremental keys**: store `path`, `content_hash` per block, and `commit`.
   Blocks whose hash already exists in `index.json` are not sent to Step B.

Output: section and block evidence nodes, plus the deterministic edges.

### Step B: Structured extraction with a closed schema (LLM)

Send only the blocks that are new or changed, grouped by section, to the model
with Structured Outputs (JSON Schema) or an equivalent strict prompt. The
response must match this shape:

```json
{
  "entities": [
    {
      "type": "microservice",
      "name": "Auth Service",
      "aliases": ["AuthService"]
    }
  ],
  "relations": [
    {
      "source": "microservice:auth-service",
      "type": "DEFINES_RULE",
      "target": "rule:refresh-rotation",
      "quote": "Refresh tokens are rotated on every use.",
      "evidence": "docs/auth.md#jwt-refresh/b-3f9a1c2d",
      "confidence": 0.92
    }
  ]
}
```

Rules enforced on the model output:

- `type` for entities and `type` for relations must be from the closed vocabulary.
- `quote` must be an exact substring of the cited block text. If it is not,
  the relation is rejected. This check is deterministic.
- `evidence` must be an ID produced in Step A for that block.
- Confidence below `0.6` is not written; it goes to unresolved candidates.

### Step C: Entity resolution and idempotent upsert

1. **Normalize** each name: Unicode NFKD, strip accents, lowercase, replace
   spaces, `_`, `.` with `-`, collapse repeats. `AuthService`, `auth-service`,
   and `auth_service` normalize to `auth-service`.
2. **Alias lookup**: match the normalized name against existing nodes' `aliases`
   and IDs. Cross-language aliases (for example `Servicio de Autenticación`) are
   stored as aliases of the canonical node, not as new nodes.
3. **Type-aware match**: a match counts only when the type is the same. A
   `component:auth` and a `microservice:auth-service` are different nodes.
4. **Ambiguity**: when two existing nodes match, or the match is only
   semantic, do not merge. Record the candidate in `index.json` under
   `unresolved` for review.
5. **Upsert**: write nodes and edges by `id`. Re-running the pipeline on the same
   input produces the same files. Never create a second node for an existing ID.

### Step D: Git synchronization (CI/CD)

Run on pushes that touch `*.md` or `docs/**`, and on the code paths that feed
Step B when code analysis is enabled.

1. **Detect changes** since the last indexed commit stored in `index.json`:

   ```bash
   git diff --name-status -M <last_commit>..HEAD -- '*.md'
   ```

2. **Deleted files (`D`)**: set every evidence node for that path to `removed`.
   Remove the path's edges whose evidence list is now empty.
3. **Modified files (`M`)**: re-run Step A. Blocks whose hash disappeared become
   `stale`, then `removed` after the new extraction completes. Edges that depend
   only on stale evidence are removed.
4. **Renamed files (`R`)**: treat as delete plus add. Pinned `docthis:id` values
   keep the knowledge nodes; evidence IDs change and are reported.
5. **Added or changed blocks**: run Steps B and C only for them.
6. **Commit the artifact**: write `.docthis/graph/*` and update
   `index.json.last_commit` in the same commit, or publish the files as a CI
   artifact. Regenerate `PROJECT_CONTEXT.md` from the graph.
7. **Fail the job** if any edge references a missing evidence ID, if any `quote`
   fails verification, if `nodes.jsonl` contains duplicate IDs, if any internal
   Markdown link targets a missing file or section, or if any repository path
   written in backticks (for example `src/routes/orders.ts`) does not exist.
   Link and path checks run on every push, even when no extraction is needed.

## Code Analysis Procedure

Use this procedure for code repositories. Each finding gets a code evidence ID.

1. **Stack**: languages and versions from manifests (`package.json`, `go.mod`,
   `pom.xml`, `build.gradle`, `pyproject.toml`, `*.csproj`, `Cargo.toml`) and
   toolchain files (`.nvmrc`, `global.json`, `rust-toolchain.toml`).
2. **Assembly**: entry points, build/test/run commands from manifests, `Makefile`,
   scripts, and README; required environment variable names (never values);
   containers and orchestration (`Dockerfile`, `docker-compose*.yml`, Kubernetes,
   Helm, Terraform); CI/CD (`.github/workflows/*`, `.gitlab-ci.yml`, `Jenkinsfile`).
3. **Interfaces**: HTTP routes (method, path, auth, request and response shape),
   GraphQL schemas, gRPC/Protobuf services, WebSocket channels, OpenAPI and
   AsyncAPI specs, published and consumed events, scheduled jobs.
4. **Data**: entities, schema and migrations, keys, foreign keys, and which
   repository reads or writes each table.
5. **Rules**: validations, invariants, permission checks, limits, and conditional
   branches. Record a rule only when code enforces it; cite the condition.
6. **Dependencies**: outbound clients and their target services, producers and
   consumers of events, shared databases, third-party services, shared packages.
7. **Cross-cutting**: authentication and authorization mechanisms, resilience
   (timeouts, retries, circuit breakers, idempotency, dead-letter queues),
   observability libraries, and the error response format.

If a category has no evidence, write "Not found in the analyzed code". Do not
invent nodes or edges to fill it.

## PROJECT_CONTEXT.md

Rendered from the graph in this order. Keep headings exact.

```markdown
# Project Context: <Name>

> One-paragraph summary.

**Scope:** <repositories with links> **Generated:** <YYYY-MM-DD> at <commit>
**Focus:** <user focus or "Full system">

## Overview

## Repositories and Microservices

## Components

## Endpoints

## Data Model (tables and ownership)

## Events and External Systems

## Business Rules

## Architecture Diagram

## Component Diagram

## Class Diagram

## Decisions (ADRs)

## Key Concepts

## Cross-Repository Dependencies

## Key Interaction Sequence Diagrams

## State Lifecycle Diagrams

## Entity-Relationship Diagram

## Risks, Gaps, and Unresolved Candidates

## Evidence Index
```

Each table row includes the node ID in code format and a link to its evidence:

```markdown
| ID                      | Name                         | Summary                                            | Evidence                                             |
| ----------------------- | ---------------------------- | -------------------------------------------------- | ---------------------------------------------------- |
| `rule:refresh-rotation` | Refresh tokens rotate on use | Old token is invalidated when a new one is issued. | [docs/auth.md#jwt-refresh](docs/auth.md#jwt-refresh) |
```

Each section and block in the generated file carries its own ID. Put the
`<!-- docthis:id=... -->` marker before each block that is cited elsewhere.

### Diagrams

Diagrams are required deliverables, not optional decoration. Analyze source code,
Markdown, schemas, and configuration for structural relationships and render
every diagram type supported by evidence. Do not restrict diagram generation to
relationships already present in the graph: extract the required typed edges
from code evidence, then render the graph.

#### Required diagram checklist

For every analyzed software repository, generate:

1. **Architecture diagram** (`flowchart LR`): always include the repository,
   discovered applications/services, external dependencies, and data stores.
   A single-repository system still gets a diagram showing its deployable unit
   and its evidenced dependencies. If there are no evidenced dependencies, show
   the system boundary and its internal units rather than omitting the diagram.
2. **Component diagram** (`flowchart TD`): include when source layout or code
   reveals modules, layers, adapters, controllers, workers, or other distinct
   components. Show containment and dependency/call relationships.
3. **Class/domain diagram** (`classDiagram`): include when code defines classes,
   interfaces, domain entities, or explicit type relationships. Show inheritance,
   implementation, and associations when evidenced.
4. **Sequence diagram** (`sequenceDiagram`): include at least one for each
   primary use case or critical flow discoverable from routes, handlers, jobs,
   event consumers/producers, and service calls. Show the real participants,
   request/event, response, and significant branch or failure path.
5. **ER diagram** (`erDiagram`): include when schemas, ORM models, or migrations
   define persisted tables/entities. Include evidenced foreign keys and cardinality.
6. **State diagram** (`stateDiagram-v2`): include for each important entity with
   explicit statuses or transitions in code or documentation.

Do not invent elements to satisfy the checklist. If a type is not supported,
omit only that type and state under the corresponding heading which sources
were checked and why evidence was insufficient. Never omit a supported diagram.
For repositories with no software source (documentation-only scope), generate
diagrams from documented components and relationships where available and state
when the documentation does not support one.

#### Diagram construction rules

- **Architecture flowchart edges:** use `CONTAINS`, `DEPENDS_ON`, `CALLS`,
  `EXPOSES`, `READS_FROM`, `WRITES_TO`, `PUBLISHES`, and `CONSUMES` as supported.
- **Component flowchart edges:** use `CONTAINS`, `USES`, and `CALLS`.
- **Class diagram edges:** use `EXTENDS`, `IMPLEMENTS`, and `USES` only when the
  corresponding code relationship is evidenced. Include class attributes or
  method signatures only when found in code.
- **Sequence diagrams:** order messages by execution path. Use `CALLS` for
  synchronous invocations and `PUBLISHES` / `CONSUMES` for asynchronous
  interactions. Label messages with the protocol, endpoint, event, or command.
  Add `alt` / `opt` blocks for evidenced branches and failures.
- **ER diagrams:** use `FOREIGN_KEY_TO` or schema evidence for relationships.
  Mark cardinality from constraints; do not infer it from naming alone.
- **State diagrams:** derive nodes from `state` nodes and edges from
  `TRANSITIONS_TO`. Add transition guards only when explicitly evidenced.
- Generate node labels from `name`. Map each ID to a Mermaid-safe identifier
  (`n1`, `n2`, …) and show the canonical ID in the label when names collide.
- Cite every diagram with evidence links immediately below it. Each node and edge
  must be traceable to one or more evidence IDs.
- Do not add colors, `classDef`, or style directives. Structure and edge labels
  carry the meaning.
- Split diagrams with more than about 20 nodes into focused diagrams; do not
  remove the diagram or hide relationships to meet the size guideline.
- Keep each Mermaid block syntactically valid and ensure every referenced node
  is declared.

## Source of Truth Rules

A Markdown file is only as reliable as its last review. Apply these rules when
the graph is built and when it is queried.

### Document status and freshness

- Each evidence node carries `status`, `last_reviewed`, and `owners` from the
  frontmatter. Files without these fields are marked `unversioned` in
  `PROJECT_CONTEXT.md`, and their claims are reported as unverified freshness.
- Ranking for conflicting claims, highest first: `accepted` over `draft`;
  `deprecated` and `superseded` are used only for history; then the most recent
  `last_reviewed`; then the most recent commit.

### Conflicting documents

- When two sources make incompatible claims about the same node (for example,
  two documents giving different rate limits for `endpoint:post:/orders`), the
  extractor creates a `CONTRADICTS` edge between the two claims' knowledge
  nodes, with both evidence IDs.
- Do not merge contradictory values silently. `PROJECT_CONTEXT.md` lists each
  conflict under "Risks, Gaps, and Unresolved Candidates", shows the ranked
  winner when one exists, and keeps the losing claim visible with its evidence.
- A conflict is resolved only when the higher-ranked source is `accepted` and
  the lower one is `draft`, `deprecated`, or `superseded`. Otherwise the conflict
  stays open for a human owner.

### Citation requirement for agents that query the graph

When an agent answers questions from the graph, the system prompt must require:

- Every factual statement cites at least one evidence ID in the form
  `<path>#<section>` or `<path>#<section>/b-<hash8>`, for example
  `docs/auth.md#jwt-refresh`.
- If the graph has no node or evidence covering the question, the agent says so
  explicitly ("Not covered by the indexed documentation") and does not infer an
  answer from general knowledge.
- If the answer depends on a conflict or a `draft` or `deprecated` source, the
  agent states that status alongside the citation.
- Answers cite code evidence (`<repo>:<path>#<symbol>`) when the claim is about
  implemented behavior, and documentation evidence when it is about intent.

## Writing Rules

- Short sentences, active voice, present tense.
- One fact per table row or list item. Each fact has an evidence link.
- Do not reproduce secrets, connection strings, tokens, or personal data.
- Do not add a node, edge, or rule that cannot be traced to evidence.
- Mark uncertain items in "Risks, Gaps, and Unresolved Candidates" rather than
  stating them.

## Process

1. Confirm repositories, Markdown sources, and focus area.
2. Run Step A on all Markdown sources. Run the code analysis procedure on code
   repositories, creating code evidence nodes.
3. Run Steps B and C for new or changed blocks and code findings.
4. Validate the graph: unique IDs, edge types in the vocabulary, source and target
   types allowed by the table, every edge evidence ID present, every quote verified.
5. Write `.docthis/graph/*` and `index.json`.
6. Render `PROJECT_CONTEXT.md` from the graph.
7. Validate the diagram checklist against code and documentation evidence.
   Confirm every supported diagram is present, citeable, syntactically valid,
   and contains no unsupported nodes or edges. A missing supported diagram is a
   failed output; add it before finishing.
8. Report: counts of nodes and edges by type, diagrams generated by type,
   diagram types omitted with evidence-based reasons, rejected quotes, unresolved
   candidates, and removed or stale evidence since the last run.

## User Instructions

1. Provide repository URLs or local paths, and the Markdown folders to index
   (default: `docs/**` and `*.md`).
2. Optionally provide a focus area, for example "payment processing and order
   cancellation". The focus limits extraction to relevant flows and rules.
3. For incremental runs, the last indexed commit is read from
   `.docthis/graph/index.json`. Without it, a full run is performed.
