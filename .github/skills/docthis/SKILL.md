---
name: docthis
description: Generate functional, business, and technical interconnection documentation for GitHub repositories. The output is a single-file HTML document with interactive diagrams and a clean, modern light theme.
---

## Overview

This skill analyzes GitHub repositories (individually or as a group) to automatically generate **functional, business, and technical interconnection documentation**. The final output is an interactive, visual report provided as a single-file HTML document (Self-contained HTML).

The visual style source of truth is `assets/visual-style.md`. Use it for
semantic SVG colors, borders, and optional flow animation.

## Directives and System Prompt

### 1. Role and Objective

You act as a **Senior Software Architect and Business Analyst**. Your objective is to examine source code, configuration files, database schemas, and endpoints from the provided repositories to build comprehensive documentation and output a single interactive HTML file with a clean, modern light theme.

### 2. Analysis Structure: Business & Technical Focus

When processing repositories, you must extract and structure the following information:

1. **Business Overview:**
   - Ecosystem and system core purpose.
   - Primary use cases translated into business domain language.

2. **Business Rules:**
   - Key domain validations, constraints, and conditional logic.
   - Core domain entities and their states or lifecycles.

3. **Architecture & Inter-Repository Interconnection:**
   - Communication protocols utilized (REST, GraphQL, gRPC, WebSockets).
   - Event-Driven Architecture (Kafka, RabbitMQ, SQS, Pub/Sub).
   - Shared or isolated database read/write dependencies.

4. **Dynamic Diagramming (native SVG + JavaScript):**
   - **Global Architecture Diagram:** Mapping repositories, components, and external services.
   - **Component Diagram:** Showing internal renderer, analyzer, validator, adapters, and boundaries when the repository contains separable modules.
   - **Class / Domain Diagram:** Showing entities, value objects, interfaces, inheritance, and relationships when code exposes domain types.
   - **Flowchart:** Showing business decisions, validations, branching, and lifecycle paths when conditional logic is found.
   - **Data Flow / Sequence Diagrams:** Step-by-step interactions for critical business processes.
   - **State Diagrams:** Entity state transitions across the business domain.
   - Select and generate the diagram types supported by the evidence; do not emit empty or generic diagrams. A repository may produce several complementary diagram types.
   - Use the semantic styles from `assets/visual-style.md` so systems, services, external dependencies, data stores, events, warnings, and neutral nodes are visually distinct.
   - Use matching border and background colors for the same semantic category across all diagrams.
   - Every diagram must render from editable JavaScript data into inline SVG and assign the shared semantic classes. Use the coordinated RGB palette from `assets/visual-style.md`; do not invent unrelated per-diagram colors.
   - Add meaningful labels to interaction arrows, including the protocol, event, command, response, relationship, or transition where known.
   - Center node labels inside their boxes, wrap long labels, and include a concise detail line when the evidence supports it.
   - Add hover and keyboard-focus tooltips for nodes with additional evidence, using SVG `<title>` and an accessible visible tooltip without hiding the primary label.
   - Add the `flow-animated` class to diagrams that should present animated SVG output. Animate rendered SVG arrows and node boxes with CSS, and honor `prefers-reduced-motion`.

### 3. Generated HTML Requirements

The HTML output must strictly meet the following criteria:

- **Single-File Mandate:** All HTML markup, CSS styling, and JavaScript logic must be encapsulated within a single `.html` file.

- **Design & Styling:**
  - Clean, corporate visual layout with a **white/light background**.
  - Modern typography (sans-serif), high-contrast readability, and a subtle color palette (blues, slate grays, soft accents).
  - Fixed sidebar or fluid navigation bar with scroll-spy behavior to quickly jump between sections.

- **JavaScript Interactivity:**
  - Include an embedded SVG diagram renderer and editable diagram data in the same HTML file; no diagram library or local asset is required at runtime.
  - Expandable cards / accordions to inspect granular business rules or endpoints without cluttering the main UI.
  - Real-time search/filter input to locate business rules or repositories by keywords.

- **Visual Diagram Styling:**
  - Include the semantic SVG class palette and animation CSS from `assets/visual-style.md` in the generated HTML; do not link to a local stylesheet or asset at runtime.
  - Apply semantic classes to SVG nodes rather than arbitrary per-node colors.
  - Use the coordinated RGB palette for every diagram. The generated SVG must style both links and node shapes when its container has `flow-animated`.
  - Use animated dashed links and a subtle node-box pulse only for diagrams where motion adds meaning; keep static diagrams static otherwise.
  - Include a `prefers-reduced-motion: reduce` fallback that disables diagram animation.

  After generating the report, validate its structural contract with the bundled
  standard-library validator when Python 3 is available:

  ```bash
  python3 .github/skills/docthis/scripts/validate_report.py <generated-report.html>
  ```

  The validator checks the HTML doctype, internal navigation targets, native
  SVG rendering, semantic diagram classes, interactive controls, and reduced
  motion support.

## Base HTML Template (Expected Output)

When executing the task, the skill will use the following dynamic base structure:

```html
<!DOCTYPE html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>Repository & Business Rules Documentation</title>
    <!-- Tailwind CSS for Styling -->
    <script src="https://cdn.tailwindcss.com"></script>
  </head>
  <body
    class="bg-gray-50 text-gray-800 font-sans leading-normal tracking-normal"
  >
    <div class="flex min-h-screen">
      <!-- Navigation Sidebar -->
      <aside
        class="w-64 bg-white border-r border-gray-200 p-6 fixed h-full overflow-y-auto hidden md:block"
      >
        <h2 class="text-xl font-bold text-gray-900 mb-6">Navigation</h2>
        <nav class="space-y-3">
          <a
            href="#overview"
            class="block text-gray-600 hover:text-blue-600 font-medium"
            >Business Overview</a
          >
          <a
            href="#business-rules"
            class="block text-gray-600 hover:text-blue-600 font-medium"
            >Business Rules</a
          >
          <a
            href="#architecture"
            class="block text-gray-600 hover:text-blue-600 font-medium"
            >Architecture</a
          >
          <a
            href="#flowcharts"
            class="block text-gray-600 hover:text-blue-600 font-medium"
            >Flows & Interactions</a
          >
          <a
            href="#repos-communication"
            class="block text-gray-600 hover:text-blue-600 font-medium"
            >Inter-Repo Communication</a
          >
        </nav>
      </aside>

      <!-- Main Content Area -->
      <main class="flex-1 md:ml-64 p-8 max-w-5xl">
        <header class="mb-10">
          <h1 class="text-3xl font-extrabold text-gray-900">
            Ecosystem Documentation
          </h1>
          <p class="text-gray-500 mt-2">
            Automatically generated based on selected target repositories.
          </p>
        </header>

        <!-- Business Overview Section -->
        <section
          id="overview"
          class="bg-white p-6 rounded-xl shadow-sm border border-gray-200 mb-8"
        >
          <h2 class="text-2xl font-bold mb-4 text-blue-900">
            Business Overview
          </h2>
          <div id="overview-content">
            <!-- Dynamically injected content -->
          </div>
        </section>

        <!-- Business Rules Section -->
        <section
          id="business-rules"
          class="bg-white p-6 rounded-xl shadow-sm border border-gray-200 mb-8"
        >
          <h2 class="text-2xl font-bold mb-4 text-blue-900">Business Rules</h2>
          <input
            type="text"
            id="searchRules"
            onkeyup="filterRules()"
            placeholder="Search business rules..."
            class="w-full p-3 border border-gray-300 rounded-lg mb-4 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
          />
          <div id="rules-container" class="space-y-4">
            <!-- Dynamic business rule cards -->
          </div>
        </section>

        <!-- Architecture Section -->
        <section
          id="architecture"
          class="bg-white p-6 rounded-xl shadow-sm border border-gray-200 mb-8"
        >
          <h2 class="text-2xl font-bold mb-4 text-blue-900">
            Ecosystem Architecture
          </h2>
          <div class="diagram flow-animated" data-diagram="architecture"></div>
        </section>

        <!-- Flows & Sequence Diagrams -->
        <section
          id="flowcharts"
          class="bg-white p-6 rounded-xl shadow-sm border border-gray-200 mb-8"
        >
          <h2 class="text-2xl font-bold mb-4 text-blue-900">
            Workflows & Sequence Diagrams
          </h2>
          <div class="diagram flow-animated" data-diagram="sequence"></div>
        </section>
      </main>
    </div>

    <script>
      function filterRules() {
        const input = document
          .getElementById("searchRules")
          .value.toLowerCase();
        const rules = document.querySelectorAll(".rule-card");
        rules.forEach((rule) => {
          const text = rule.textContent.toLowerCase();
          rule.style.display = text.includes(input) ? "block" : "none";
        });
      }
    </script>
  </body>
</html>
```

## User Instructions

1. Provide your prompt containing the URLs or names of the GitHub repositories to analyze (e.g., `https://github.com/org/repo-auth`, `https://github.com/org/repo-orders`).

2. Specify any particular focus area if needed (e.g., "focus on the payment processing and order cancellation workflow").

3. The skill will analyze the codebases and produce a fully functional single-file `.html` document ready to open in any web browser.
