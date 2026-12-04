# DocThis SVG Visual Style

Use native SVG diagrams rendered from editable JavaScript data. Keep labels
readable and reuse the same semantic class for the same component category in
every diagram.

## Semantic RGB palette

```css
.diagram-node--system { fill:rgb(231,239,255); stroke:rgb(126,158,222); }
.diagram-node--service { fill:rgb(231,247,252); stroke:rgb(102,177,200); }
.diagram-node--external { fill:rgb(255,247,224); stroke:rgb(214,169,91); }
.diagram-node--data { fill:rgb(232,248,237); stroke:rgb(111,180,132); }
.diagram-node--event { fill:rgb(247,238,255); stroke:rgb(171,126,207); }
.diagram-node--warning { fill:rgb(255,238,238); stroke:rgb(214,126,126); }
.diagram-node--neutral { fill:rgb(244,247,250); stroke:rgb(151,164,181); }
```

The coordinated blue, cyan, amber, green, purple, red, and slate RGB values
must remain consistent across all diagrams. Do not introduce unrelated
per-diagram colors.

## Editable diagram model

Each diagram should be represented by data objects, for example:

```js
{
  nodes: [
    { id: "api", label: "Order API", detail: "REST boundary", kind: "system", x: 80, y: 80 }
  ],
  links: [
    { from: "api", to: "db", label: "SQL read/write" }
  ]
}
```

The renderer should create inline SVG `<g>`, `<rect>`, `<text>`, `<path>`, and
arrow-marker elements. Node groups receive
`diagram-node diagram-node--<kind>` and links receive `diagram-edge`. Use
`text-anchor:middle` and `dominant-baseline:middle` for centered labels, wrap
long labels into multiple `<tspan>` lines, and render optional `detail` text
below the primary label.

When a node has `detail` or additional evidence, add an SVG `<title>` and a
visible tooltip on `mouseenter`. The tooltip must disappear on `mouseleave`,
remain keyboard-accessible through `focus`/`blur`, and never replace the
visible primary label.

## Diagram selection

Choose diagram types from repository evidence:

- Architecture and components for modules, services, adapters, stores, and external boundaries.
- Class/domain diagrams for classes, interfaces, entities, value objects, and relationships.
- Flowcharts for branching rules, validations, commands, and business processes.
- Sequence diagrams for ordered calls, events, requests, and responses.
- State diagrams for explicit lifecycle states and transitions.
- Data-flow diagrams for reads, writes, transformations, and event movement.

Generate multiple complementary diagrams when the analysis supports them, but
do not fabricate nodes or relationships that are not evidenced in the source.

## Animation

Add `flow-animated` to diagrams where activity should be emphasized. CSS
animates both SVG arrows and node boxes:

```css
@keyframes docthis-flow {
  to { stroke-dashoffset:-20; }
}
@keyframes docthis-node-pulse {
  0%, 100% { filter:drop-shadow(0 0 0 rgba(37,99,235,0)); }
  50% { filter:drop-shadow(0 0 5px rgba(37,99,235,.28)); }
}
.flow-animated .diagram-edge {
  stroke-dasharray:8 6;
  animation:docthis-flow 1.4s linear infinite;
}
.flow-animated .diagram-node {
  transform-box:fill-box;
  transform-origin:center;
  animation:docthis-node-pulse 2.4s ease-in-out infinite;
}
@media (prefers-reduced-motion:reduce) {
  .flow-animated .diagram-edge,
  .flow-animated .diagram-node {
    animation:none;
    filter:none;
  }
}
```

Use:

```html
<div class="diagram flow-animated" data-diagram="architecture"></div>
```
