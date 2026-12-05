---
generator: HandOff247
id: "file:handoff247/report.py"
type: File
source: "handoff247/report.py"
---

# `handoff247/report.py`

> The standard hand-over report. `build` makes one model (`report.json`, schema `handoff247.report/1`): fourteen sections that are always present, each a list of blocks; `to_markdown` and `to_html` render that model and r…

- **Class:** File — A file of the project (images and other assets are left out).
- **Language:** Python
- **Kind of file:** code
- **Lines:** 1045
- **Source:** [handoff247/report.py](../../../../handoff247/report.py)

**Notes from the previous owner**

> The standard hand-over report. `build` makes one model (`report.json`, schema `handoff247.report/1`): fourteen sections that are always present, each a list of blocks; `to_markdown` and `to_html` render that model and read nothing else, which is why the three files cannot disagree. Open checklist rows become findings through the `CHECKS` table (fixed id, priority, action). It adds no analysis: every row comes from `project.links`, and values of settings are deliberately left out. The HTML template is complete without scripts (print uses that); the script only adds sorting, filtering, search, folding and CSV export. Section ids, table ids and finding ids are the stable part of form 1: changing one is a breaking change.

**imports** →

- [`handoff247/__init__.py`](handoff247____init__.py.md) · [handoff247/report.py:19](../../../../handoff247/report.py#L19)
- [`handoff247/connect.py`](handoff247__connect.py.md) · [handoff247/report.py:20](../../../../handoff247/report.py#L20)
- [`handoff247/explore.py`](handoff247__explore.py.md) · [handoff247/report.py:21](../../../../handoff247/report.py#L21)
- [`handoff247/labels.py`](handoff247__labels.py.md) · [handoff247/report.py:22](../../../../handoff247/report.py#L22)
- [`handoff247/leaving.py`](handoff247__leaving.py.md) · [handoff247/report.py:19](../../../../handoff247/report.py#L19)
- [`handoff247/notes.py`](handoff247__notes.py.md) · [handoff247/report.py:23](../../../../handoff247/report.py#L23)

**refers to** →

- [`HANDOFF.notes.md`](HANDOFF.notes.md.md) · [handoff247/report.py:161](../../../../handoff247/report.py#L161)
- [`README.md`](README.md.md) · [handoff247/report.py:204](../../../../handoff247/report.py#L204)

**mentions** →

- [`cdn.jsdelivr.net`](../hosts.md) · [handoff247/report.py:26](../../../../handoff247/report.py#L26)

**is part of** ←

- [`handoff247`](../areas/handoff247.md)

**is imported by** ←

- [`handoff247/build.py`](handoff247__build.py.md) · [handoff247/build.py:9](../../../../handoff247/build.py#L9)
- [`handoff247/cli.py`](handoff247__cli.py.md) · [handoff247/cli.py:45](../../../../handoff247/cli.py#L45)
- [`handoff247/mcp.py`](handoff247__mcp.py.md) · [handoff247/mcp.py:27](../../../../handoff247/mcp.py#L27)

## Comment in the file

The standard hand-over report: the same numbered sections for every project, in three forms. *(module docstring)*

## Defined here

- `at` — function, [line 74](../../../../handoff247/report.py#L74)
- `where` — function, [line 78](../../../../handoff247/report.py#L78) — A cell of source locations.
- `code` — function, [line 87](../../../../handoff247/report.py#L87)
- `tag` — function, [line 91](../../../../handoff247/report.py#L91)
- `table` — function, [line 95](../../../../handoff247/report.py#L95)
- `text` — function, [line 100](../../../../handoff247/report.py#L100)
- `note` — function, [line 104](../../../../handoff247/report.py#L104) — What a person wrote under a notes heading, or the open question when nothing was written.
- `figures` — function, [line 111](../../../../handoff247/report.py#L111)
- `bars` — function, [line 115](../../../../handoff247/report.py#L115)
- `findings` — function, [line 120](../../../../handoff247/report.py#L120) — Open points of the hand-over checklist, each with a fixed id and a priority.
- `build` — function, [line 161](../../../../handoff247/report.py#L161) — The report as data.
- `worst` — function, [line 503](../../../../handoff247/report.py#L503) — The highest priority that has an open finding, or ''.
- `fails` — function, [line 508](../../../../handoff247/report.py#L508) — True when a finding at ``level`` or above is open (``level``: high, medium or low).
- `to_text` — function, [line 514](../../../../handoff247/report.py#L514) — A few lines for the terminal.
- `cell_text` — function, [line 533](../../../../handoff247/report.py#L533) — A cell as plain text: what the filter, the sort and the CSV export see.
- `to_markdown` — function, [line 590](../../../../handoff247/report.py#L590)
- `heading` — function, [line 612](../../../../handoff247/report.py#L612) — '3.
- `to_html` — function, [line 727](../../../../handoff247/report.py#L727) — One self-contained page.
- `to_json` — function, [line 754](../../../../handoff247/report.py#L754)
