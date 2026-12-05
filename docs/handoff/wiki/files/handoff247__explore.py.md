---
generator: HandOff247
id: "file:handoff247/explore.py"
type: File
source: "handoff247/explore.py"
---

# `handoff247/explore.py`

> `Explorer` answers a successor's questions from the journeys model: `users`/`user_flow` (from a user type), `find` (from words on a screen or a user's request), `asset` (from an asset or table), `impact` (from code), `f…

- **Class:** File — A file of the project (images and other assets are left out).
- **Language:** Python
- **Kind of file:** code
- **Lines:** 909
- **Source:** [handoff247/explore.py](../../../../handoff247/explore.py)

**Notes from the previous owner**

> `Explorer` answers a successor's questions from the journeys model: `users`/`user_flow` (from a user type), `find` (from words on a screen or a user's request), `asset` (from an asset or table), `impact` (from code), `feature` (everything about one feature) and `overview` (the whole project). The pages, the MCP tools and `handoff247 trace` all call it, so they cannot disagree. `applies` keeps a GET link from being credited with what the POST branch of the same handler does. Every answer carries `not_verified` and the reminder that a condition in the code is not a diagnosis of a live problem.

**defines** →

- `Explorer` · [handoff247/explore.py:73](../../../../handoff247/explore.py#L73)

**imports** →

- [`handoff247/journeys.py`](handoff247__journeys.py.md) · [handoff247/explore.py:19](../../../../handoff247/explore.py#L19)

**refers to** →

- [`README.md`](README.md.md) · [handoff247/explore.py:773](../../../../handoff247/explore.py#L773)

**is part of** ←

- [`handoff247`](../areas/handoff247.md)

**is imported by** ←

- [`handoff247/cli.py`](handoff247__cli.py.md) · [handoff247/cli.py:192](../../../../handoff247/cli.py#L192)
- [`handoff247/mcp.py`](handoff247__mcp.py.md) · [handoff247/mcp.py:28](../../../../handoff247/mcp.py#L28)
- [`handoff247/mermaid.py`](handoff247__mermaid.py.md) · [handoff247/mermaid.py:473](../../../../handoff247/mermaid.py#L473)
- [`handoff247/ontology.py`](handoff247__ontology.py.md) · [handoff247/ontology.py:172](../../../../handoff247/ontology.py#L172)
- [`handoff247/render_users.py`](handoff247__render_users.py.md) · [handoff247/render_users.py:13](../../../../handoff247/render_users.py#L13)
- [`handoff247/report.py`](handoff247__report.py.md) · [handoff247/report.py:21](../../../../handoff247/report.py#L21)
- [`handoff247/wiki.py`](handoff247__wiki.py.md) · [handoff247/wiki.py:32](../../../../handoff247/wiki.py#L32)
- [`tests/test_explore.py`](tests__test_explore.py.md) · [tests/test_explore.py:14](../../../../tests/test_explore.py#L14)
- [`tests/test_handoff.py`](tests__test_handoff.py.md) · [tests/test_handoff.py:556](../../../../tests/test_handoff.py#L556)
- [`tests/test_review_pages.py`](tests__test_review_pages.py.md) · [tests/test_review_pages.py:26](../../../../tests/test_review_pages.py#L26)

## Comment in the file

Questions a successor asks, answered from the model in ``journeys.py``. *(module docstring)*

## Defined here

- `applies` — function, [line 31](../../../../handoff247/explore.py#L31) — False when an effect sits under ``if request.method == …`` for another HTTP method than the one a control uses: a link (GET) to a page does not run what its form (POST) runs.
- `tokens` — function, [line 45](../../../../handoff247/explore.py#L45)
- `Explorer` — class, [line 73](../../../../handoff247/explore.py#L73)
- `Explorer.inline_checks` — method, [line 94](../../../../handoff247/explore.py#L94) — Conditions in the handler that stop with abort(401/403) and for which no user type was derived.
- `Explorer.who` — method, [line 101](../../../../handoff247/explore.py#L101)
- `Explorer.access_note` — method, [line 108](../../../../handoff247/explore.py#L108) — What must be said wherever such a feature is listed under ``anyone``; empty when nothing needs saying.
- `Explorer.feature_gaps` — method, [line 116](../../../../handoff247/explore.py#L116) — The gaps the model recorded at the place of this feature's route, e.g.
- `Explorer.screen_access_note` — method, [line 146](../../../../handoff247/explore.py#L146) — What stands in place of ``anyone`` wherever such a screen is shown; empty when nothing needs saying.
- `Explorer.screen_note` — method, [line 156](../../../../handoff247/explore.py#L156) — The longer note for such a screen: each listed feature with the place of its condition.
- `Explorer.seen_by` — method, [line 162](../../../../handoff247/explore.py#L162) — ``who_sees`` worded for display: the note stands where an unqualified ``anyone`` would.
- `Explorer.who_sees` — method, [line 175](../../../../handoff247/explore.py#L175) — The user types a screen is listed under; used to match.
- `Explorer.screen_terms` — method, [line 190](../../../../handoff247/explore.py#L190) — Terms of a screen, then those of the layouts it extends and the partials it includes.
- `Explorer.triggers` — method, [line 205](../../../../handoff247/explore.py#L205) — Where on which screen a user starts this feature.
- `Explorer.label` — method, [line 225](../../../../handoff247/explore.py#L225) — A feature named the way a user would: by the control that starts it or the page it shows.
- `Explorer.handoffs_from` — method, [line 235](../../../../handoff247/explore.py#L235) — Who picks the work up after this feature.
- `Explorer.handoffs_to` — method, [line 272](../../../../handoff247/explore.py#L272)
- `Explorer.users` — method, [line 284](../../../../handoff247/explore.py#L284)
- `Explorer.user_flow` — method, [line 309](../../../../handoff247/explore.py#L309)
- `Explorer.feature` — method, [line 365](../../../../handoff247/explore.py#L365)
- `Explorer.find` — method, [line 506](../../../../handoff247/explore.py#L506)
- `Explorer.asset` — method, [line 609](../../../../handoff247/explore.py#L609)
- `Explorer.impact` — method, [line 650](../../../../handoff247/explore.py#L650)
- `Explorer.overview` — method, [line 770](../../../../handoff247/explore.py#L770)
- `format_find` — function, [line 842](../../../../handoff247/explore.py#L842)
- `format_feature` — function, [line 879](../../../../handoff247/explore.py#L879)
