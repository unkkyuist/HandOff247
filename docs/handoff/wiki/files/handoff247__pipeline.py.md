---
generator: HandOff247
id: "file:handoff247/pipeline.py"
type: File
source: "handoff247/pipeline.py"
---

# `handoff247/pipeline.py`

> analyze_project(): inventory, per-file analysis, linking.

- **Class:** File — A file of the project (images and other assets are left out).
- **Language:** Python
- **Kind of file:** code
- **Lines:** 22
- **Source:** [handoff247/pipeline.py](../../../../handoff247/pipeline.py)

**Notes from the previous owner**

> analyze_project(): inventory, per-file analysis, linking.

**imports** →

- [`handoff247/__init__.py`](handoff247____init__.py.md) · [handoff247/pipeline.py:6](../../../../handoff247/pipeline.py#L6)
- [`handoff247/analyzers/__init__.py`](handoff247__analyzers____init__.py.md) · [handoff247/pipeline.py:6](../../../../handoff247/pipeline.py#L6)
- [`handoff247/connect.py`](handoff247__connect.py.md) · [handoff247/pipeline.py:7](../../../../handoff247/pipeline.py#L7)
- [`handoff247/inventory.py`](handoff247__inventory.py.md) · [handoff247/pipeline.py:8](../../../../handoff247/pipeline.py#L8)
- [`handoff247/journeys.py`](handoff247__journeys.py.md) · [handoff247/pipeline.py:6](../../../../handoff247/pipeline.py#L6)
- [`handoff247/leaving.py`](handoff247__leaving.py.md) · [handoff247/pipeline.py:6](../../../../handoff247/pipeline.py#L6)
- [`handoff247/model.py`](handoff247__model.py.md) · [handoff247/pipeline.py:9](../../../../handoff247/pipeline.py#L9)

**is part of** ←

- [`handoff247`](../areas/handoff247.md)

**is imported by** ←

- [`handoff247/cli.py`](handoff247__cli.py.md) · [handoff247/cli.py:13](../../../../handoff247/cli.py#L13)
- [`handoff247/mcp.py`](handoff247__mcp.py.md) · [handoff247/mcp.py:30](../../../../handoff247/mcp.py#L30)
- [`handoff247/workspace.py`](handoff247__workspace.py.md) · [handoff247/workspace.py:22](../../../../handoff247/workspace.py#L22)
- [`tests/test_analyzers.py`](tests__test_analyzers.py.md) · [tests/test_analyzers.py:178](../../../../tests/test_analyzers.py#L178)
- [`tests/test_diagram.py`](tests__test_diagram.py.md) · [tests/test_diagram.py:15](../../../../tests/test_diagram.py#L15)
- [`tests/test_explore.py`](tests__test_explore.py.md) · [tests/test_explore.py:15](../../../../tests/test_explore.py#L15)
- [`tests/test_handlers.py`](tests__test_handlers.py.md) · [tests/test_handlers.py:18](../../../../tests/test_handlers.py#L18)
- [`tests/test_handoff.py`](tests__test_handoff.py.md) · [tests/test_handoff.py:19](../../../../tests/test_handoff.py#L19)
- [`tests/test_journeys.py`](tests__test_journeys.py.md) · [tests/test_journeys.py:13](../../../../tests/test_journeys.py#L13)
- [`tests/test_leaving.py`](tests__test_leaving.py.md) · [tests/test_leaving.py:15](../../../../tests/test_leaving.py#L15)
- [`tests/test_notes.py`](tests__test_notes.py.md) · [tests/test_notes.py:16](../../../../tests/test_notes.py#L16)
- [`tests/test_ontology.py`](tests__test_ontology.py.md) · [tests/test_ontology.py:16](../../../../tests/test_ontology.py#L16)
- [`tests/test_pages.py`](tests__test_pages.py.md) · [tests/test_pages.py:16](../../../../tests/test_pages.py#L16)
- [`tests/test_report.py`](tests__test_report.py.md) · [tests/test_report.py:23](../../../../tests/test_report.py#L23)
- [`tests/test_review_handlers.py`](tests__test_review_handlers.py.md) · [tests/test_review_handlers.py:21](../../../../tests/test_review_handlers.py#L21)
- [`tests/test_review_notes.py`](tests__test_review_notes.py.md) · [tests/test_review_notes.py:21](../../../../tests/test_review_notes.py#L21)
- [`tests/test_review_pages.py`](tests__test_review_pages.py.md) · [tests/test_review_pages.py:28](../../../../tests/test_review_pages.py#L28)
- [`tests/test_review_routes.py`](tests__test_review_routes.py.md) · [tests/test_review_routes.py:16](../../../../tests/test_review_routes.py#L16)
- [`tests/test_users_page.py`](tests__test_users_page.py.md) · [tests/test_users_page.py:15](../../../../tests/test_users_page.py#L15)
- [`tests/test_wiki.py`](tests__test_wiki.py.md) · [tests/test_wiki.py:109](../../../../tests/test_wiki.py#L109)

## Comment in the file

Scan → analyze each file → link files together. *(module docstring)*

## Defined here

- `analyze_project` — function, [line 12](../../../../handoff247/pipeline.py#L12)
