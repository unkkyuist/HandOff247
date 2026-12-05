---
generator: HandOff247
id: "file:handoff247/mermaid.py"
type: File
source: "handoff247/mermaid.py"
---

# `handoff247/mermaid.py`

> Builds the six diagrams. `users_map` groups screens by who sees them and joins them through the states and files that pass work on. `system` collapses launch scripts into one node when there are more than three; `code`…

- **Class:** File — A file of the project (images and other assets are left out).
- **Language:** Python
- **Kind of file:** code
- **Lines:** 548
- **Source:** [handoff247/mermaid.py](../../../../handoff247/mermaid.py)

**Notes from the previous owner**

> Builds the six diagrams. `users_map` groups screens by who sees them and joins them through the states and files that pass work on. `system` collapses launch scripts into one node when there are more than three; `code` hides incoming arrows of shared foundations (hubs) so the rest stays readable.

**defines** →

- `Flow` · [handoff247/mermaid.py:37](../../../../handoff247/mermaid.py#L37)

**imports** →

- [`handoff247/connect.py`](handoff247__connect.py.md) · [handoff247/mermaid.py:10](../../../../handoff247/mermaid.py#L10)
- [`handoff247/explore.py`](handoff247__explore.py.md) · [handoff247/mermaid.py:473](../../../../handoff247/mermaid.py#L473)
- [`handoff247/journeys.py`](handoff247__journeys.py.md) · [handoff247/mermaid.py:474](../../../../handoff247/mermaid.py#L474)
- [`handoff247/labels.py`](handoff247__labels.py.md) · [handoff247/mermaid.py:11](../../../../handoff247/mermaid.py#L11)
- [`handoff247/model.py`](handoff247__model.py.md) · [handoff247/mermaid.py:12](../../../../handoff247/mermaid.py#L12)

**is part of** ←

- [`handoff247`](../areas/handoff247.md)

**is imported by** ←

- [`handoff247/build.py`](handoff247__build.py.md) · [handoff247/build.py:10](../../../../handoff247/build.py#L10)
- [`handoff247/mcp.py`](handoff247__mcp.py.md) · [handoff247/mcp.py:327](../../../../handoff247/mcp.py#L327)
- [`handoff247/render_md.py`](handoff247__render_md.py.md) · [handoff247/render_md.py:9](../../../../handoff247/render_md.py#L9)
- [`handoff247/workspace.py`](handoff247__workspace.py.md) · [handoff247/workspace.py:20](../../../../handoff247/workspace.py#L20)
- [`tests/test_diagram.py`](tests__test_diagram.py.md) · [tests/test_diagram.py:14](../../../../tests/test_diagram.py#L14)
- [`tests/test_review_notes.py`](tests__test_review_notes.py.md) · [tests/test_review_notes.py:20](../../../../tests/test_review_notes.py#L20)

**is referred to by** ←

- [`tests/test_pages.py`](tests__test_pages.py.md) · [tests/test_pages.py:18](../../../../tests/test_pages.py#L18)

## Comment in the file

Mermaid flowchart builders. *(module docstring)*

## Defined here

- `esc` — function, [line 28](../../../../handoff247/mermaid.py#L28)
- `Flow` — class, [line 37](../../../../handoff247/mermaid.py#L37)
- `Flow.node` — method, [line 50](../../../../handoff247/mermaid.py#L50)
- `Flow.edge` — method, [line 62](../../../../handoff247/mermaid.py#L62)
- `Flow.group` — method, [line 70](../../../../handoff247/mermaid.py#L70)
- `Flow.render` — method, [line 79](../../../../handoff247/mermaid.py#L79)
- `short` — function, [line 83](../../../../handoff247/mermaid.py#L83)
- `display` — function, [line 87](../../../../handoff247/mermaid.py#L87) — File name, or the full path when another file has the same name.
- `holes` — function, [line 94](../../../../handoff247/mermaid.py#L94) — Interpolation holes such as {DateTime.UtcNow:yyyyMMdd} shown as *.
- `system_map` — function, [line 125](../../../../handoff247/mermaid.py#L125) — Launchers → program → modes → interfaces → dispatch table, with the clients that call in.
- `startup` — function, [line 286](../../../../handoff247/mermaid.py#L286) — Every observed 'X starts Y' link: launch scripts, build outputs, MCP client configs, CI.
- `operations` — function, [line 336](../../../../handoff247/mermaid.py#L336) — Per dispatch table: who calls which group of operations, and which component handles them.
- `code_map` — function, [line 384](../../../../handoff247/mermaid.py#L384) — File-level dependency map grouped by folder.
- `areas_map` — function, [line 446](../../../../handoff247/mermaid.py#L446) — Folder-level overview with file counts and aggregated links between folders.
- `users_map` — function, [line 470](../../../../handoff247/mermaid.py#L470) — Screens grouped by who sees them, joined through the states and files that pass work from one user type to the next.
- `all_diagrams` — function, [line 541](../../../../handoff247/mermaid.py#L541)
