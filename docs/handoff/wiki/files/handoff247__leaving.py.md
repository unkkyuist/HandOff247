---
generator: HandOff247
id: "file:handoff247/leaving.py"
type: File
source: "handoff247/leaving.py"
---

# `handoff247/leaving.py`

> The handover findings: Git state (uncommitted, commits on no remote, stashes, authors), files Git ignores that are present, absolute paths, hosts in URLs, TODO comments, key and token patterns, declared tool versions, a…

- **Class:** File — A file of the project (images and other assets are left out).
- **Language:** Python
- **Kind of file:** code
- **Lines:** 394
- **Source:** [handoff247/leaving.py](../../../../handoff247/leaving.py)

**Notes from the previous owner**

> The handover findings: Git state (uncommitted, commits on no remote, stashes, authors), files Git ignores that are present, absolute paths, hosts in URLs, TODO comments, key and token patterns, declared tool versions, and the readiness rows. Two rules to keep: a secret hit records file, line and kind but never the value, and anything that cannot be known is left out (no history figures for shallow clones, no "pushed" row without a remote). `JUNK_DIRS` decides which ignored folders are build output; add to it when a pack lists noise.

**defines** →

- [`handoff247/leaving.py:268`](../operations.md) · [handoff247/leaving.py:268](../../../../handoff247/leaving.py#L268)

**imports** →

- [`handoff247/inventory.py`](handoff247__inventory.py.md) · [handoff247/leaving.py:15](../../../../handoff247/leaving.py#L15)
- [`handoff247/model.py`](handoff247__model.py.md) · [handoff247/leaving.py:16](../../../../handoff247/leaving.py#L16)

**refers to** →

- [`HANDOFF.notes.md`](HANDOFF.notes.md.md) · [handoff247/leaving.py:18](../../../../handoff247/leaving.py#L18)
- [`README.md`](README.md.md) · [handoff247/leaving.py:68](../../../../handoff247/leaving.py#L68)
- [`pyproject.toml`](pyproject.toml.md) · [handoff247/leaving.py:250](../../../../handoff247/leaving.py#L250)

**starts** →

- [`git`](../commands.md) · [handoff247/leaving.py:75](../../../../handoff247/leaving.py#L75)

**is part of** ←

- [`handoff247`](../areas/handoff247.md)

**is imported by** ←

- [`handoff247/cli.py`](handoff247__cli.py.md) · [handoff247/cli.py:10](../../../../handoff247/cli.py#L10)
- [`handoff247/connect.py`](handoff247__connect.py.md) · [handoff247/connect.py:11](../../../../handoff247/connect.py#L11)
- [`handoff247/handlers.py`](handoff247__handlers.py.md) · [handoff247/handlers.py:139](../../../../handoff247/handlers.py#L139)
- [`handoff247/mcp.py`](handoff247__mcp.py.md) · [handoff247/mcp.py:27](../../../../handoff247/mcp.py#L27)
- [`handoff247/pipeline.py`](handoff247__pipeline.py.md) · [handoff247/pipeline.py:6](../../../../handoff247/pipeline.py#L6)
- [`handoff247/render_md.py`](handoff247__render_md.py.md) · [handoff247/render_md.py:6](../../../../handoff247/render_md.py#L6)
- [`handoff247/report.py`](handoff247__report.py.md) · [handoff247/report.py:19](../../../../handoff247/report.py#L19)
- [`handoff247/summarize.py`](handoff247__summarize.py.md) · [handoff247/summarize.py:27](../../../../handoff247/summarize.py#L27)
- [`handoff247/workspace.py`](handoff247__workspace.py.md) · [handoff247/workspace.py:16](../../../../handoff247/workspace.py#L16)

## Comment in the file

What the code alone cannot hand over: unfinished work, things that exist only on the computer the pack was generated on, accounts and services, tools to install, people. *(module docstring)*

## Defined here

- `git_state` — function, [line 82](../../../../handoff247/leaving.py#L82) — State of the checkout the pack is generated from.
- `local_only` — function, [line 129](../../../../handoff247/leaving.py#L129) — Files and folders Git ignores that are present in this checkout: the successor will not get them through the repository.
- `prerequisites` — function, [line 239](../../../../handoff247/leaving.py#L239) — Runtimes and tool versions the project declares.
- `commands_used` — function, [line 290](../../../../handoff247/leaving.py#L290) — Well-known command-line tools the project's scripts and configs start.
- `secret_env` — function, [line 303](../../../../handoff247/leaving.py#L303)
- `collect` — function, [line 311](../../../../handoff247/leaving.py#L311) — Fill ``project.links['leaving']``.
- `start_known` — function, [line 330](../../../../handoff247/leaving.py#L330)
- `readiness` — function, [line 336](../../../../handoff247/leaving.py#L336) — The handover checklist: one row per check, state 'ok', 'todo' or 'na' (cannot be known).
- `score` — function, [line 392](../../../../handoff247/leaving.py#L392)
