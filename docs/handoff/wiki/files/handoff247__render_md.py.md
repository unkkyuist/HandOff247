---
generator: HandOff247
id: "file:handoff247/render_md.py"
type: File
source: "handoff247/render_md.py"
---

# `handoff247/render_md.py`

> The Markdown pages except USERS.md (render_users.py writes that one); `handover()` puts each of the leaver's answers next to what `leaving.py` found. `Linker` decides how file:line references are linked: relative when t…

- **Class:** File — A file of the project (images and other assets are left out).
- **Language:** Python
- **Kind of file:** code
- **Lines:** 674
- **Source:** [handoff247/render_md.py](../../../../handoff247/render_md.py)

**Notes from the previous owner**

> The Markdown pages except USERS.md (render_users.py writes that one); `handover()` puts each of the leaver's answers next to what `leaving.py` found. `Linker` decides how file:line references are linked: relative when the pack is inside the project, GitHub blob URLs at the exact commit when it is outside, plain text otherwise.

**defines** →

- `Linker` · [handoff247/render_md.py:18](../../../../handoff247/render_md.py#L18)
- `Pages` · [handoff247/render_md.py:66](../../../../handoff247/render_md.py#L66)

**imports** →

- [`handoff247/__init__.py`](handoff247____init__.py.md) · [handoff247/render_md.py:6](../../../../handoff247/render_md.py#L6)
- [`handoff247/connect.py`](handoff247__connect.py.md) · [handoff247/render_md.py:7](../../../../handoff247/render_md.py#L7)
- [`handoff247/labels.py`](handoff247__labels.py.md) · [handoff247/render_md.py:8](../../../../handoff247/render_md.py#L8)
- [`handoff247/leaving.py`](handoff247__leaving.py.md) · [handoff247/render_md.py:6](../../../../handoff247/render_md.py#L6)
- [`handoff247/mermaid.py`](handoff247__mermaid.py.md) · [handoff247/render_md.py:9](../../../../handoff247/render_md.py#L9)
- [`handoff247/model.py`](handoff247__model.py.md) · [handoff247/render_md.py:10](../../../../handoff247/render_md.py#L10)
- [`handoff247/notes.py`](handoff247__notes.py.md) · [handoff247/render_md.py:11](../../../../handoff247/render_md.py#L11)
- [`handoff247/render_users.py`](handoff247__render_users.py.md) · [handoff247/render_md.py:255](../../../../handoff247/render_md.py#L255)

**refers to** →

- [`README.md`](README.md.md) · [handoff247/render_md.py:111](../../../../handoff247/render_md.py#L111)

**mentions** →

- [`github.com`](../hosts.md) · [handoff247/render_md.py:658](../../../../handoff247/render_md.py#L658)

**is part of** ←

- [`handoff247`](../areas/handoff247.md)

**is imported by** ←

- [`handoff247/build.py`](handoff247__build.py.md) · [handoff247/build.py:14](../../../../handoff247/build.py#L14)
- [`handoff247/cli.py`](handoff247__cli.py.md) · [handoff247/cli.py:382](../../../../handoff247/cli.py#L382)
- [`handoff247/mcp.py`](handoff247__mcp.py.md) · [handoff247/mcp.py:451](../../../../handoff247/mcp.py#L451)
- [`handoff247/render_users.py`](handoff247__render_users.py.md) · [handoff247/render_users.py:553](../../../../handoff247/render_users.py#L553)
- [`handoff247/wiki.py`](handoff247__wiki.py.md) · [handoff247/wiki.py:33](../../../../handoff247/wiki.py#L33)
- [`handoff247/workspace.py`](handoff247__workspace.py.md) · [handoff247/workspace.py:24](../../../../handoff247/workspace.py#L24)
- [`tests/test_leaving.py`](tests__test_leaving.py.md) · [tests/test_leaving.py:92](../../../../tests/test_leaving.py#L92)
- [`tests/test_review_notes.py`](tests__test_review_notes.py.md) · [tests/test_review_notes.py:22](../../../../tests/test_review_notes.py#L22)

**is referred to by** ←

- [`tests/test_pages.py`](tests__test_pages.py.md) · [tests/test_pages.py:18](../../../../tests/test_pages.py#L18)

## Comment in the file

Markdown pages of the handoff pack. *(module docstring)*

## Defined here

- `Linker` — class, [line 18](../../../../handoff247/render_md.py#L18) — Turns file:line into a link.
- `cell` — function, [line 34](../../../../handoff247/render_md.py#L34)
- `table` — function, [line 38](../../../../handoff247/render_md.py#L38)
- `mermaid_block` — function, [line 47](../../../../handoff247/render_md.py#L47)
- `note_block` — function, [line 53](../../../../handoff247/render_md.py#L53)
- `more` — function, [line 60](../../../../handoff247/render_md.py#L60)
- `Pages` — class, [line 66](../../../../handoff247/render_md.py#L66)
- `Pages.header` — method, [line 82](../../../../handoff247/render_md.py#L82)
- `Pages.L` — method, [line 96](../../../../handoff247/render_md.py#L96)
- `Pages.importance` — method, [line 99](../../../../handoff247/render_md.py#L99) — Files a successor should open first, with the reason (all derived from facts).
- `Pages.undocumented` — method, [line 143](../../../../handoff247/render_md.py#L143)
- `Pages.readme` — method, [line 154](../../../../handoff247/render_md.py#L154)
- `Pages.users` — method, [line 254](../../../../handoff247/render_md.py#L254)
- `Pages.ready` — method, [line 259](../../../../handoff247/render_md.py#L259)
- `Pages.where` — method, [line 264](../../../../handoff247/render_md.py#L264)
- `Pages.topic` — method, [line 267](../../../../handoff247/render_md.py#L267)
- `Pages.handover` — method, [line 271](../../../../handoff247/render_md.py#L271)
- `Pages.running` — method, [line 404](../../../../handoff247/render_md.py#L404)
- `Pages.connections` — method, [line 480](../../../../handoff247/render_md.py#L480)
- `Pages.codemap` — method, [line 542](../../../../handoff247/render_md.py#L542)
- `Pages.file_cards` — method, [line 577](../../../../handoff247/render_md.py#L577)
- `make_linker` — function, [line 646](../../../../handoff247/render_md.py#L646)
