---
generator: HandOff247
id: "file:handoff247/cli.py"
type: File
source: "handoff247/cli.py"
---

# `handoff247/cli.py`

> Seven commands: `go`, `build`, `report`, `notes`, `check`, `mcp`, `trace`. `report` writes only the standard report (`--format`, `--stdout`, `--fail-on` for CI). `trace` answers a question from the user's side (a reques…

- **Class:** File — A file of the project (images and other assets are left out).
- **Language:** Python
- **Kind of file:** code
- **Lines:** 396
- **Source:** [handoff247/cli.py](../../../../handoff247/cli.py)

**Notes from the previous owner**

> Seven commands: `go`, `build`, `report`, `notes`, `check`, `mcp`, `trace`. `report` writes only the standard report (`--format`, `--stdout`, `--fail-on` for CI). `trace` answers a question from the user's side (a request in words, a user type, a feature, an asset, a code file) without writing a pack. A first argument that is not a command is taken as a folder for `go`. `go` decides between one project and a folder of projects (`workspace.is_workspace`), then does notes + build + report. `check --min N` exits 1 when fewer than N% of files have notes, which is how CI can enforce documentation.

**defines** →

- [`build`](../subcommands.md) · [handoff247/cli.py:267](../../../../handoff247/cli.py#L267)
- [`check`](../subcommands.md) · [handoff247/cli.py:292](../../../../handoff247/cli.py#L292)
- [`go`](../subcommands.md) · [handoff247/cli.py:257](../../../../handoff247/cli.py#L257)
- [`mcp`](../subcommands.md) · [handoff247/cli.py:295](../../../../handoff247/cli.py#L295)
- [`notes`](../subcommands.md) · [handoff247/cli.py:290](../../../../handoff247/cli.py#L290)
- [`report`](../subcommands.md) · [handoff247/cli.py:275](../../../../handoff247/cli.py#L275)
- [`trace`](../subcommands.md) · [handoff247/cli.py:298](../../../../handoff247/cli.py#L298)

**imports** →

- [`handoff247/__init__.py`](handoff247____init__.py.md) · [handoff247/cli.py:10](../../../../handoff247/cli.py#L10)
- [`handoff247/build.py`](handoff247__build.py.md) · [handoff247/cli.py:11](../../../../handoff247/cli.py#L11)
- [`handoff247/explore.py`](handoff247__explore.py.md) · [handoff247/cli.py:192](../../../../handoff247/cli.py#L192)
- [`handoff247/leaving.py`](handoff247__leaving.py.md) · [handoff247/cli.py:10](../../../../handoff247/cli.py#L10)
- [`handoff247/mcp.py`](handoff247__mcp.py.md) · [handoff247/cli.py:325](../../../../handoff247/cli.py#L325)
- [`handoff247/notes.py`](handoff247__notes.py.md) · [handoff247/cli.py:12](../../../../handoff247/cli.py#L12)
- [`handoff247/pipeline.py`](handoff247__pipeline.py.md) · [handoff247/cli.py:13](../../../../handoff247/cli.py#L13)
- [`handoff247/render_md.py`](handoff247__render_md.py.md) · [handoff247/cli.py:382](../../../../handoff247/cli.py#L382)
- [`handoff247/report.py`](handoff247__report.py.md) · [handoff247/cli.py:45](../../../../handoff247/cli.py#L45)
- [`handoff247/summarize.py`](handoff247__summarize.py.md) · [handoff247/cli.py:10](../../../../handoff247/cli.py#L10)
- [`handoff247/translate.py`](handoff247__translate.py.md) · [handoff247/cli.py:10](../../../../handoff247/cli.py#L10)
- [`handoff247/workspace.py`](handoff247__workspace.py.md) · [handoff247/cli.py:10](../../../../handoff247/cli.py#L10)

**refers to** →

- [`README.md`](README.md.md) · [handoff247/cli.py:112](../../../../handoff247/cli.py#L112)

**mentions** →

- [`github.com`](../hosts.md) · [handoff247/cli.py:272](../../../../handoff247/cli.py#L272)

**is part of** ←

- [`handoff247`](../areas/handoff247.md)

**is imported by** ←

- [`handoff247/__main__.py`](handoff247____main__.py.md) · [handoff247/__main__.py:1](../../../../handoff247/__main__.py#L1)
- [`handoff247/mcp.py`](handoff247__mcp.py.md) · [handoff247/mcp.py:439](../../../../handoff247/mcp.py#L439)
- [`tests/test_cli.py`](tests__test_cli.py.md) · [tests/test_cli.py:17](../../../../tests/test_cli.py#L17)
- [`tests/test_explore.py`](tests__test_explore.py.md) · [tests/test_explore.py:253](../../../../tests/test_explore.py#L253)
- [`tests/test_handlers.py`](tests__test_handlers.py.md) · [tests/test_handlers.py:16](../../../../tests/test_handlers.py#L16)
- [`tests/test_handoff.py`](tests__test_handoff.py.md) · [tests/test_handoff.py:17](../../../../tests/test_handoff.py#L17)
- [`tests/test_notes.py`](tests__test_notes.py.md) · [tests/test_notes.py:15](../../../../tests/test_notes.py#L15)
- [`tests/test_report.py`](tests__test_report.py.md) · [tests/test_report.py:20](../../../../tests/test_report.py#L20)
- [`tests/test_review_handlers.py`](tests__test_review_handlers.py.md) · [tests/test_review_handlers.py:18](../../../../tests/test_review_handlers.py#L18)
- [`tests/test_viewer.py`](tests__test_viewer.py.md) · [tests/test_viewer.py:16](../../../../tests/test_viewer.py#L16)

## Comment in the file

Command line: build a pack, create/extend the notes file, check documentation coverage. *(module docstring)*

## Defined here

- `main` — function, [line 240](../../../../handoff247/cli.py#L240)
