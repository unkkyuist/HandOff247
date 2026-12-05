---
generator: HandOff247
id: "file:handoff247/mcp.py"
type: File
source: "handoff247/mcp.py"
---

# `handoff247/mcp.py`

> The MCP server (`handoff247 mcp`): newline-delimited JSON-RPC on stdin/stdout, with `sys.stdout` pointed at stderr so stray prints cannot corrupt the protocol. Thirteen tools; only `handoff_write_note` and `handoff_buil…

- **Class:** File — A file of the project (images and other assets are left out).
- **Language:** Python
- **Kind of file:** code
- **Lines:** 672
- **Source:** [handoff247/mcp.py](../../../../handoff247/mcp.py)

**Notes from the previous owner**

> The MCP server (`handoff247 mcp`): newline-delimited JSON-RPC on stdin/stdout, with `sys.stdout` pointed at stderr so stray prints cannot corrupt the protocol. Thirteen tools; only `handoff_write_note` and `handoff_build` write. `handoff_overview` is the briefing an agent starts with; `handoff_users`, `handoff_request`, `handoff_feature`, `handoff_asset` and `handoff_impact` are thin wrappers over `explore.Explorer`; `handoff_page` renders any page of the pack in memory, and the same pages are offered as MCP resources when the server was started with a project folder. `handoff_write_note` accepts only skeleton headings (plus `Op:` for real operations), never overwrites filled text without `replace`, rejects key-like text and appends the agent mark. The analysed project is cached per folder and dropped after every write.

**defines** →

- [`handoff247/mcp.py:587`](../operations.md) · [handoff247/mcp.py:587](../../../../handoff247/mcp.py#L587)
- `Server` · [handoff247/mcp.py:283](../../../../handoff247/mcp.py#L283)
- `ToolError` · [handoff247/mcp.py:234](../../../../handoff247/mcp.py#L234)

**imports** →

- [`handoff247/__init__.py`](handoff247____init__.py.md) · [handoff247/mcp.py:27](../../../../handoff247/mcp.py#L27)
- [`handoff247/cli.py`](handoff247__cli.py.md) · [handoff247/mcp.py:439](../../../../handoff247/mcp.py#L439)
- [`handoff247/explore.py`](handoff247__explore.py.md) · [handoff247/mcp.py:28](../../../../handoff247/mcp.py#L28)
- [`handoff247/leaving.py`](handoff247__leaving.py.md) · [handoff247/mcp.py:27](../../../../handoff247/mcp.py#L27)
- [`handoff247/mermaid.py`](handoff247__mermaid.py.md) · [handoff247/mcp.py:327](../../../../handoff247/mcp.py#L327)
- [`handoff247/notes.py`](handoff247__notes.py.md) · [handoff247/mcp.py:29](../../../../handoff247/mcp.py#L29)
- [`handoff247/ontology.py`](handoff247__ontology.py.md) · [handoff247/mcp.py:27](../../../../handoff247/mcp.py#L27)
- [`handoff247/pipeline.py`](handoff247__pipeline.py.md) · [handoff247/mcp.py:30](../../../../handoff247/mcp.py#L30)
- [`handoff247/render_md.py`](handoff247__render_md.py.md) · [handoff247/mcp.py:451](../../../../handoff247/mcp.py#L451)
- [`handoff247/report.py`](handoff247__report.py.md) · [handoff247/mcp.py:27](../../../../handoff247/mcp.py#L27)
- [`handoff247/summarize.py`](handoff247__summarize.py.md) · [handoff247/mcp.py:27](../../../../handoff247/mcp.py#L27)
- [`handoff247/translate.py`](handoff247__translate.py.md) · [handoff247/mcp.py:27](../../../../handoff247/mcp.py#L27)
- [`handoff247/wiki.py`](handoff247__wiki.py.md) · [handoff247/mcp.py:27](../../../../handoff247/mcp.py#L27)

**refers to** →

- [`README.md`](README.md.md) · [handoff247/mcp.py:335](../../../../handoff247/mcp.py#L335)

**is part of** ←

- [`handoff247`](../areas/handoff247.md)

**is imported by** ←

- [`handoff247/cli.py`](handoff247__cli.py.md) · [handoff247/cli.py:325](../../../../handoff247/cli.py#L325)
- [`tests/test_report.py`](tests__test_report.py.md) · [tests/test_report.py:21](../../../../tests/test_report.py#L21)

## Comment in the file

MCP server (stdio, JSON-RPC 2.0, one message per line) so an AI agent can work with a project it has never seen: get a briefing of the whole project, follow what each kind of user sees and does, trace a user's request from their own words to the code, read any page of the pack, the ontology and the… *(module docstring)*

## Defined here

- `states_secret` — function, [line 225](../../../../handoff247/mcp.py#L225) — True when a note states a key, token or password instead of saying where it is kept.
- `ToolError` — class, [line 234](../../../../handoff247/mcp.py#L234)
- `Server` — class, [line 283](../../../../handoff247/mcp.py#L283)
- `Server.root` — method, [line 291](../../../../handoff247/mcp.py#L291)
- `Server.model` — method, [line 300](../../../../handoff247/mcp.py#L300)
- `Server.forget` — method, [line 313](../../../../handoff247/mcp.py#L313)
- `Server.explorer` — method, [line 318](../../../../handoff247/mcp.py#L318)
- `Server.pages` — method, [line 322](../../../../handoff247/mcp.py#L322) — Every page of the pack as text, rendered once per project and kept until a note changes.
- `Server.handoff_overview` — method, [line 348](../../../../handoff247/mcp.py#L348)
- `Server.handoff_users` — method, [line 356](../../../../handoff247/mcp.py#L356)
- `Server.handoff_request` — method, [line 363](../../../../handoff247/mcp.py#L363)
- `Server.handoff_feature` — method, [line 371](../../../../handoff247/mcp.py#L371)
- `Server.handoff_asset` — method, [line 377](../../../../handoff247/mcp.py#L377)
- `Server.handoff_impact` — method, [line 383](../../../../handoff247/mcp.py#L383)
- `Server.handoff_page` — method, [line 390](../../../../handoff247/mcp.py#L390)
- `Server.handoff_report` — method, [line 413](../../../../handoff247/mcp.py#L413)
- `Server.handoff_build` — method, [line 436](../../../../handoff247/mcp.py#L436)
- `Server.handoff_todo` — method, [line 447](../../../../handoff247/mcp.py#L447)
- `Server.handoff_search` — method, [line 471](../../../../handoff247/mcp.py#L471)
- `Server.handoff_entity` — method, [line 484](../../../../handoff247/mcp.py#L484)
- `Server.handoff_source` — method, [line 508](../../../../handoff247/mcp.py#L508)
- `Server.handoff_write_note` — method, [line 530](../../../../handoff247/mcp.py#L530)
- `Server.handle` — method, [line 578](../../../../handoff247/mcp.py#L578)
- `serve` — function, [line 648](../../../../handoff247/mcp.py#L648)
