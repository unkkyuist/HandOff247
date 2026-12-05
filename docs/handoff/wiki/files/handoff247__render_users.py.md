---
generator: HandOff247
id: "file:handoff247/render_users.py"
type: File
source: "handoff247/render_users.py"
---

# `handoff247/render_users.py`

> Markdown for USERS.md and for the wiki pages of user types, features, screens, assets and data tables. `Ctx` holds how to link a source line and another page from where the text will live, so the same section renders in…

- **Class:** File — A file of the project (images and other assets are left out).
- **Language:** Python
- **Kind of file:** code
- **Lines:** 643
- **Source:** [handoff247/render_users.py](../../../../handoff247/render_users.py)

**Notes from the previous owner**

> Markdown for USERS.md and for the wiki pages of user types, features, screens, assets and data tables. `Ctx` holds how to link a source line and another page from where the text will live, so the same section renders in the pack root and two folders down in the wiki.

**defines** →

- `Ctx` · [handoff247/render_users.py:166](../../../../handoff247/render_users.py#L166)

**imports** →

- [`handoff247/explore.py`](handoff247__explore.py.md) · [handoff247/render_users.py:13](../../../../handoff247/render_users.py#L13)
- [`handoff247/journeys.py`](handoff247__journeys.py.md) · [handoff247/render_users.py:14](../../../../handoff247/render_users.py#L14)
- [`handoff247/labels.py`](handoff247__labels.py.md) · [handoff247/render_users.py:15](../../../../handoff247/render_users.py#L15)
- [`handoff247/render_md.py`](handoff247__render_md.py.md) · [handoff247/render_users.py:553](../../../../handoff247/render_users.py#L553)

**is part of** ←

- [`handoff247`](../areas/handoff247.md)

**is imported by** ←

- [`handoff247/render_md.py`](handoff247__render_md.py.md) · [handoff247/render_md.py:255](../../../../handoff247/render_md.py#L255)
- [`handoff247/wiki.py`](handoff247__wiki.py.md) · [handoff247/wiki.py:31](../../../../handoff247/wiki.py#L31)
- [`tests/test_review_pages.py`](tests__test_review_pages.py.md) · [tests/test_review_pages.py:29](../../../../tests/test_review_pages.py#L29)
- [`tests/test_users_page.py`](tests__test_users_page.py.md) · [tests/test_users_page.py:16](../../../../tests/test_users_page.py#L16)

## Comment in the file

Markdown for the user-context view: USERS.md and the wiki pages of user types, features, screens, assets and data tables. *(module docstring)*

## Defined here

- `plain` — function, [line 33](../../../../handoff247/render_users.py#L33) — Text read from the project, placed outside a code span: shown as the characters it is.
- `neutral` — function, [line 50](../../../../handoff247/render_users.py#L50) — ``plain`` for a sentence that may hold code spans: every ``&`` and ``<`` outside a code span is escaped, a code span stays raw.
- `is_user_type` — function, [line 57](../../../../handoff247/render_users.py#L57) — False for the sentence Explorer.who() returns when no user type was derived.
- `cell` — function, [line 62](../../../../handoff247/render_users.py#L62) — A table cell put together from parts that were escaped where they entered it.
- `table` — function, [line 71](../../../../handoff247/render_users.py#L71)
- `code` — function, [line 81](../../../../handoff247/render_users.py#L81) — A code span that shows ``text`` exactly as it was read: a backtick in it is kept by using a fence one longer than its longest run, padded with the one space CommonMark strips.
- `user_label` — function, [line 92](../../../../handoff247/render_users.py#L92) — ``inline``: some feature of this user type has a handler condition that stops with abort(401/403), so "no role check found" alone would be wrong for it.
- `inline_note` — function, [line 100](../../../../handoff247/render_users.py#L100) — Wording for a feature with no derived user type whose handler stops with abort(401/403).
- `inline_features` — function, [line 111](../../../../handoff247/render_users.py#L111) — Feature id → inline_note, for the features that have one.
- `screen_not_derived` — function, [line 117](../../../../handoff247/render_users.py#L117) — The sentence said in place of ``anyone`` for a screen that is only shown by handlers that stop with abort(401/403) on a condition (``screen["access_not_derived"]``).
- `seen_names` — function, [line 145](../../../../handoff247/render_users.py#L145) — ``names`` as they are shown for the screen ``sid``: ``anyone`` gives way to the sentence above.
- `affected_names` — function, [line 152](../../../../handoff247/render_users.py#L152) — User types reached through several screens: ``anyone`` gives way to the sentence only when every one of those screens that anyone is listed for is such a screen.
- `stops_note` — function, [line 162](../../../../handoff247/render_users.py#L162)
- `Ctx` — class, [line 166](../../../../handoff247/render_users.py#L166) — Where a page lives: how to link a source line and how to link another page from here.
- `Ctx.ent` — method, [line 172](../../../../handoff247/render_users.py#L172)
- `Ctx.feat` — method, [line 176](../../../../handoff247/render_users.py#L176)
- `Ctx.screen` — method, [line 179](../../../../handoff247/render_users.py#L179)
- `Ctx.user` — method, [line 182](../../../../handoff247/render_users.py#L182)
- `Ctx.users` — method, [line 187](../../../../handoff247/render_users.py#L187)
- `Ctx.seen` — method, [line 190](../../../../handoff247/render_users.py#L190) — Who sees the screen ``sid``, never ``anyone`` alone when only a handler condition lets them in.
- `Ctx.who` — method, [line 194](../../../../handoff247/render_users.py#L194) — The user types of one feature.
- `Ctx.asset` — method, [line 204](../../../../handoff247/render_users.py#L204)
- `Ctx.data` — method, [line 207](../../../../handoff247/render_users.py#L207)
- `Ctx.at` — method, [line 210](../../../../handoff247/render_users.py#L210)
- `short` — function, [line 214](../../../../handoff247/render_users.py#L214) — File name of a screen, or its whole path when another screen has the same name.
- `does` — function, [line 220](../../../../handoff247/render_users.py#L220) — One line on what a feature changes, for a table cell.
- `then` — function, [line 256](../../../../handoff247/render_users.py#L256)
- `user_section` — function, [line 268](../../../../handoff247/render_users.py#L268)
- `feature_card` — function, [line 341](../../../../handoff247/render_users.py#L341)
- `screen_section` — function, [line 402](../../../../handoff247/render_users.py#L402)
- `asset_section` — function, [line 439](../../../../handoff247/render_users.py#L439)
- `data_section` — function, [line 486](../../../../handoff247/render_users.py#L486)
- `gap_lines` — function, [line 521](../../../../handoff247/render_users.py#L521)
- `users_page` — function, [line 525](../../../../handoff247/render_users.py#L525)
