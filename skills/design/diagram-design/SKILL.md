---
name: diagram-design
description: Use when generating a document, deck, or diagram.
version: 3.0.0
author: Cathryn Lavery, adapted for MITRA
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [diagram, document, html, svg, deck]
    related_skills: [upgrad-client-html, architecture-diagram, docx, powerpoint, pdf]
---

# Diagram Design

Own the figure inside any work product. Prose skills own sentences. Client HTML skills own page chrome and brand. This skill owns whether a figure exists, which one type it is, how dense it is, and how it is drawn. Grammar lives in this skill's references/, not in a Downloads clone.

Source grammar: cathrynlavery/diagram-design (MIT), adapted. Do not restyle a client page to that repo's coral/Geist defaults.

## When to Use

- Any MD, HTML, DOC, PPTX, or figure written as a work product, including a client page.
- A section where a picture would teach more than a paragraph, a table, or a bullet list.

Don't use for:

- A list of things. Use a table or bullets.
- Attribute-only before/after. Use a table. Topology change uses Architecture delta.
- One-shape decoration. Write the sentence.
- Client wording. anirudh-writing-engine owns text he will send.
- Page shell, palette, and type of an upGrad client HTML file. upgrad-client-html owns those. This skill still decides the figure.

Before drawing, ask: would the reader learn more from this than from a well-written paragraph? If no, do not draw.

## Procedure

1. Pick the surface from the ask. Client TOC, proposal, programme page, or deck with no format named: HTML only. Do not write a PDF unless this turn asked for one.
2. If behavior, state, enforcement, or risk is the point, choose one semantic pattern, then the nearest type. Otherwise choose one type from the table. One grammar. Do not mix.
3. State type, size preset, and what the budget will cut, in one line beside the deliverable. Do not stop a client deliverable to run the upstream style-guide interview.
4. Load the type file before drawing: skill_view(name='diagram-design', file_path='references/type-<slug>.md'). If a pattern was chosen, also load references/semantic-patterns.md.
5. Draw. Run the remove test and the connector rules. Save. Run Verification.

Completion: the file exists at the path you will report, the type is one of the table, and either self_check passed or the failure is named.

## Surface

- Client HTML: inline SVG in the page. No fonts.googleapis.com. No fonts.gstatic.com. Client tokens win over paper/ink/accent below. Accent still means 1-2 focal nodes, not a wash.
- Internal HTML figure: light paper default. Tokens: paper #f5f5f5, ink #2d3142, muted for secondary, accent #bf4520 on at most 2 nodes. Sans for names. Mono only for ports, commands, and URLs. No JetBrains Mono. No dark background, no cyan or purple glow, no drop shadow, corner radius 6-10px or none.
- architecture-diagram's dark cyan palette and JetBrains Mono are banned while this skill is loaded, unless this turn explicitly asked for that dark poster and accepted the look.
- MD: prose in the note. If a figure is warranted, write a sibling HTML file and link its absolute path. Do not ship Mermaid as the finished figure.
- DOCX: only if this turn asked for Word. Draw HTML first. Export a PNG with scripts/export_png.py only to embed. Do not invent a second visual system in the doc.
- PPTX: only if this turn named pptx. One diagram per slide. Size preset slide-16x9. Otherwise an HTML deck.
- PDF: only if this turn asked for PDF. Render the HTML. Do not design a separate PDF layout.
- Save a date-prefixed copy under C:/Users/aniru/Downloads/Mitra Artifacts. If the figure must sit beside its brief, that copy stays canonical and the Artifacts file is the duplicate.

Size presets: doc-inline (default), doc-wide, slide-16x9, slide-4x3, fit. Detail: balanced (12 nodes) unless the ask says faithful or simplified.

## Type table

Showing this, use this, then load that file:

- Components and connections: Architecture, references/type-architecture.md
- Before/after topology plus a changes ledger: Architecture delta, references/type-architecture-delta.md
- Legacy landscape by phase: IT current-state, references/type-it-state.md
- Branches: Flowchart, references/type-flowchart.md
- Time-ordered messages: Sequence, references/type-sequence.md
- States, guards, terminals: State machine, references/type-state.md
- Entities and fields: ER, references/type-er.md
- Events in time: Timeline, references/type-timeline.md
- Handoffs across roles: Swimlane, references/type-swimlane.md
- Two-axis position: Quadrant, references/type-quadrant.md
- Scores across 3-5 criteria: Radar, references/type-radar.md
- Cyclic categories, radius is magnitude: Polar, references/type-polar.md
- A cycle that feeds itself: Loop, references/type-loop.md
- Containment: Nested, references/type-nested.md
- Parent and children: Tree, references/type-tree.md
- Ownership and escalation: Org chart, references/type-org-chart.md
- Stacked layers: Layer stack, references/type-layers.md
- Parts pulled apart: Exploded, references/type-exploded.md
- Floor or site from above: Axonometric plan, references/type-axonometric-plan.md
- Set overlap: Venn, references/type-venn.md
- Rank or drop-off: Pyramid, references/type-pyramid.md
- Category comparison: Bar, references/type-bar.md
- Start total to end total: Waterfall, references/type-waterfall.md
- Part of a whole: Treemap, references/type-treemap.md
- Grid of values: Heatmap, references/type-heatmap.md
- Trend, slope, rank over snapshots: Line, references/type-line.md
- Tasks on a calendar: Gantt, references/type-gantt.md
- Two or three variables: Scatter, references/type-scatter.md
- End-to-end stack: High-level, references/type-high-level.md
- Multi-actor process: Process, references/type-process.md
- Tiered data quality: Medallion, references/type-medallion.md
- Who touches data at each step: Data flow, references/type-data-flow.md
- Sources to core to consumers: DP integration, references/type-dp-integration.md
- Access by role: DP security matrix, references/type-dp-security-matrix.md
- Quantity splitting, width is amount: Sankey, references/type-sankey.md
- Causes of one effect: Fishbone, references/type-fishbone.md
- Build, buy, and what is moving: Wardley, references/type-wardley.md
- Work by state and WIP limits: Kanban, references/type-kanban.md
- What a person does and feels: Journey, references/type-journey.md
- Customer vs hidden service: Service blueprint, references/type-service-blueprint.md
- Where software runs: Deployment, references/type-deployment.md
- Dependencies and cycles: Dependency, references/type-dependency.md
- Classes and relations: UML class, references/type-uml-class.md
- Narrative cut into releases: Story map, references/type-story-map.md
- Physical tables and keys: Database schema, references/type-db-schema.md

Patterns, when behavior is the point: fan-in or bottleneck to Data flow; repeated stage slots to Process; messy input becoming a durable artifact to Data flow; two policy traces to Flowchart; trust boundaries to Architecture; controls by enforcement point to Layer stack; compensating layers to Layer stack; ID-addressable decomposition to Tree; one subject through phases and terminals to State machine. Load references/semantic-patterns.md.

If two types fit, pick the dominant axis. If a 3-column table says the same thing, use the table.

## Draw rules

Budget per figure: 9 nodes, 12 arrows, 2 accent elements, 2 callouts. Past that, split into overview and detail. Geometry on a 4px grid. Target density 4/10. Two nodes that always travel together are one node. A line that restates the layout comes out.

Connectors, all required:

1. Orthogonal only. Off-axis links are rounded elbows, r=8. A straight line only when both ends share x or y. Diagonals fail.
2. Arrow labels are 14 characters or fewer, on an opaque mask, 6-10px off the stroke, never on the line.
3. No stacked strokes. Parallel routes offset by 12px or more. One hop at a crossing.
4. Each connector on a shared edge has its own attach point, 12px apart.
5. No line passing behind a box that is not an endpoint. Reroute.
6. Draw arrows before boxes. A label mask must not sit under a node drawn later.

SVG contract: role=img, aria-labelledby, title as the first child before defs, ids prefixed with the file slug, desc is one sentence about the content. Legend is a horizontal strip under the figure, inside an expanded viewBox. min-width equals the viewBox width, wrapper overflow-x auto. No vertical writing-mode text. No shadow. No identical three-card row.

Static is the default. Motion only if this turn asked for it. Then load references/animation.md. The no-JS frame must still carry the full meaning.

Import of .drawio, Mermaid, or .excalidraw: run the matching script in scripts/ (drawio_extract.py, mermaid_extract.py, excalidraw_extract.py) with the interpreter at chosen.path in C:/MITRA/tools/python.selected.json. Redraw. Do not keep source coordinates, colors, or fonts. Do not invent a node. Do not silently drop one. Report what was merged or cut.

Templates for a standalone figure: assets/template.html (default), assets/template-dark.html, assets/template-full.html. Client pages do not use these templates; they use the client shell.

## Verification

On every HTML figure, run scripts/self_check.py with the recorded interpreter. Pass means the accessible-SVG contract and the single-file checks passed. A Windows failure is reported, not treated as a pass. Then confirm: one type, budget held or split, no diagonal connector, accent on at most 2 nodes, no Google font on a client file, file path stated.

Export to PNG or SVG only when this turn asked. Load references/export.md. Never export unprompted.
