---
generator: HandOff247
id: "file:handoff247/journeys.py"
type: File
source: "handoff247/journeys.py"
---

# `handoff247/journeys.py`

> Joins screens.py and handlers.py into `project.links["journeys"]`: user types, screens, terms, features (one per route), data tables with states, assets, hand-overs, shared functions and gaps. `match_path` fits a path w…

- **Class:** File — A file of the project (images and other assets are left out).
- **Language:** Python
- **Kind of file:** code
- **Lines:** 815
- **Source:** [handoff247/journeys.py](../../../../handoff247/journeys.py)

**Notes from the previous owner**

> Joins screens.py and handlers.py into `project.links["journeys"]`: user types, screens, terms, features (one per route), data tables with states, assets, hand-overs, shared functions and gaps. `match_path` fits a path written in a template to a route; a hole in the path only fits a route parameter, never a fixed word. A hand-over is one feature setting a column value that another feature's query filters on; it is always marked inferred. Everything that could not be connected goes to `gaps` instead of being guessed. The user types are those of the analysed application and must never be used to hide part of the pack from its reader.

**defines** →

- [`handoff247/journeys.py:238`](../operations.md) · [handoff247/journeys.py:238](../../../../handoff247/journeys.py#L238)

**imports** →

- [`handoff247/__init__.py`](handoff247____init__.py.md) · [handoff247/journeys.py:25](../../../../handoff247/journeys.py#L25)
- [`handoff247/handlers.py`](handoff247__handlers.py.md) · [handoff247/journeys.py:26](../../../../handoff247/journeys.py#L26)
- [`handoff247/model.py`](handoff247__model.py.md) · [handoff247/journeys.py:27](../../../../handoff247/journeys.py#L27)
- [`handoff247/screens.py`](handoff247__screens.py.md) · [handoff247/journeys.py:25](../../../../handoff247/journeys.py#L25)

**is part of** ←

- [`handoff247`](../areas/handoff247.md)

**is imported by** ←

- [`handoff247/explore.py`](handoff247__explore.py.md) · [handoff247/explore.py:19](../../../../handoff247/explore.py#L19)
- [`handoff247/mermaid.py`](handoff247__mermaid.py.md) · [handoff247/mermaid.py:474](../../../../handoff247/mermaid.py#L474)
- [`handoff247/ontology.py`](handoff247__ontology.py.md) · [handoff247/ontology.py:173](../../../../handoff247/ontology.py#L173)
- [`handoff247/pipeline.py`](handoff247__pipeline.py.md) · [handoff247/pipeline.py:6](../../../../handoff247/pipeline.py#L6)
- [`handoff247/render_users.py`](handoff247__render_users.py.md) · [handoff247/render_users.py:14](../../../../handoff247/render_users.py#L14)
- [`tests/test_handoff.py`](tests__test_handoff.py.md) · [tests/test_handoff.py:871](../../../../tests/test_handoff.py#L871)
- [`tests/test_review_pages.py`](tests__test_review_pages.py.md) · [tests/test_review_pages.py:27](../../../../tests/test_review_pages.py#L27)
- [`tests/test_users_page.py`](tests__test_users_page.py.md) · [tests/test_users_page.py:108](../../../../tests/test_users_page.py#L108)

## Comment in the file

The application as its users meet it. *(module docstring)*

## Defined here

- `match_path` — function, [line 50](../../../../handoff247/journeys.py#L50) — Features whose route template fits a path written in a template or script.
- `build` — function, [line 188](../../../../handoff247/journeys.py#L188)
- `attach` — function, [line 806](../../../../handoff247/journeys.py#L806)
- `empty` — function, [line 813](../../../../handoff247/journeys.py#L813)
