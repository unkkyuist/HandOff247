---
generator: HandOff247
id: "file:tests/test_users_page.py"
type: File
source: "tests/test_users_page.py"
---

# `tests/test_users_page.py`

> Regression tests for `render_users.py`: code spans and a route path that contains a backtick.

- **Class:** File — A file of the project (images and other assets are left out).
- **Language:** Python
- **Kind of file:** test
- **Lines:** 383
- **Source:** [tests/test_users_page.py](../../../../tests/test_users_page.py)

**Notes from the previous owner**

> Regression tests for `render_users.py`: code spans and a route path that contains a backtick.

**defines** →

- `BacktickRouteTest` · [tests/test_users_page.py:47](../../../../tests/test_users_page.py#L47)
- `CodeSpanTest` · [tests/test_users_page.py:21](../../../../tests/test_users_page.py#L21)
- `DynamicVerbTest` · [tests/test_users_page.py:115](../../../../tests/test_users_page.py#L115)
- `EscapeHelpersTest` · [tests/test_users_page.py:234](../../../../tests/test_users_page.py#L234)
- `EscapedMarkupTest` · [tests/test_users_page.py:187](../../../../tests/test_users_page.py#L187)
- `InlineCheckWordingTest` · [tests/test_users_page.py:82](../../../../tests/test_users_page.py#L82)
- `NotDerivedUserTypeTest` · [tests/test_users_page.py:252](../../../../tests/test_users_page.py#L252)
- `ScreenNotDerivedTest` · [tests/test_users_page.py:321](../../../../tests/test_users_page.py#L321)

**imports** →

- [`handoff247/__init__.py`](handoff247____init__.py.md) · [tests/test_users_page.py:13](../../../../tests/test_users_page.py#L13)
- [`handoff247/build.py`](handoff247__build.py.md) · [tests/test_users_page.py:14](../../../../tests/test_users_page.py#L14)
- [`handoff247/journeys.py`](handoff247__journeys.py.md) · [tests/test_users_page.py:108](../../../../tests/test_users_page.py#L108)
- [`handoff247/pipeline.py`](handoff247__pipeline.py.md) · [tests/test_users_page.py:15](../../../../tests/test_users_page.py#L15)
- [`handoff247/render_users.py`](handoff247__render_users.py.md) · [tests/test_users_page.py:16](../../../../tests/test_users_page.py#L16)

**is part of** ←

- [`tests`](../areas/tests.md)

## Comment in the file

Regression tests for the Markdown of the user-context pages (render_users.py). *(module docstring)*

## Defined here

- `CodeSpanTest` — class, [line 21](../../../../tests/test_users_page.py#L21) — A code span shows the text exactly as it was read from the code.
- `CodeSpanTest.test_plain_text_keeps_the_single_backtick_span` — method, [line 24](../../../../tests/test_users_page.py#L24)
- `CodeSpanTest.test_a_backtick_in_the_text_is_not_rewritten` — method, [line 29](../../../../tests/test_users_page.py#L29)
- `CodeSpanTest.test_the_fence_is_longer_than_the_longest_run` — method, [line 36](../../../../tests/test_users_page.py#L36)
- `CodeSpanTest.test_a_leading_or_trailing_backtick_survives` — method, [line 40](../../../../tests/test_users_page.py#L40)
- `CodeSpanTest.test_an_apostrophe_in_the_source_stays_an_apostrophe` — method, [line 43](../../../../tests/test_users_page.py#L43)
- `BacktickRouteTest` — class, [line 47](../../../../tests/test_users_page.py#L47) — USERS.md names a route with a backtick in its path as the code wrote it.
- `BacktickRouteTest.setUpClass` — method, [line 51](../../../../tests/test_users_page.py#L51)
- `BacktickRouteTest.tearDownClass` — method, [line 67](../../../../tests/test_users_page.py#L67)
- `BacktickRouteTest.test_users_page_shows_the_route_as_written` — method, [line 70](../../../../tests/test_users_page.py#L70)
- `InlineCheckWordingTest` — class, [line 82](../../../../tests/test_users_page.py#L82) — A handler that stops with abort(401/403) is never worded as having no access check.
- `InlineCheckWordingTest.link` — method, [line 88](../../../../tests/test_users_page.py#L88)
- `InlineCheckWordingTest.test_the_condition_and_its_place_are_named` — method, [line 91](../../../../tests/test_users_page.py#L91)
- `InlineCheckWordingTest.test_no_note_without_an_inline_check_or_with_a_derived_user_type` — method, [line 100](../../../../tests/test_users_page.py#L100)
- `InlineCheckWordingTest.test_the_label_of_anyone_is_qualified_when_a_feature_has_an_inline_check` — method, [line 107](../../../../tests/test_users_page.py#L107)
- `DynamicVerbTest` — class, [line 115](../../../../tests/test_users_page.py#L115) — A statement built at run time is listed with its verb and nothing else.
- `DynamicVerbTest.test_what_the_code_does_names_the_verb_only` — method, [line 118](../../../../tests/test_users_page.py#L118)
- `build_markup_pack` — function, [line 167](../../../../tests/test_users_page.py#L167) — A real pack of a small Flask app whose templates show markup as literal characters and whose /vault handler stops with abort(403) on a condition no user type was derived from.
- `outside_code` — function, [line 180](../../../../tests/test_users_page.py#L180) — The text of a Markdown page without its fenced blocks and code spans.
- `EscapedMarkupTest` — class, [line 187](../../../../tests/test_users_page.py#L187) — Text the application shows as literal characters is not markup in the Markdown pages.
- `EscapedMarkupTest.setUpClass` — method, [line 191](../../../../tests/test_users_page.py#L191)
- `EscapedMarkupTest.tearDownClass` — method, [line 198](../../../../tests/test_users_page.py#L198)
- `EscapedMarkupTest.test_no_markdown_page_carries_the_raw_tags` — method, [line 201](../../../../tests/test_users_page.py#L201)
- `EscapedMarkupTest.test_users_page_shows_the_wording_escaped` — method, [line 207](../../../../tests/test_users_page.py#L207)
- `EscapedMarkupTest.test_the_model_keeps_the_decoded_text` — method, [line 212](../../../../tests/test_users_page.py#L212)
- `EscapedMarkupTest.test_generated_line_breaks_in_cells_are_kept` — method, [line 217](../../../../tests/test_users_page.py#L217)
- `EscapeHelpersTest` — class, [line 234](../../../../tests/test_users_page.py#L234)
- `EscapeHelpersTest.test_plain_escapes_ampersand_and_less_than` — method, [line 235](../../../../tests/test_users_page.py#L235)
- `EscapeHelpersTest.test_cell_leaves_code_spans_and_its_own_line_breaks_alone` — method, [line 240](../../../../tests/test_users_page.py#L240)
- `EscapeHelpersTest.test_cell_does_not_escape_twice` — method, [line 246](../../../../tests/test_users_page.py#L246)
- `NotDerivedUserTypeTest` — class, [line 252](../../../../tests/test_users_page.py#L252) — What Explorer.who() says about a handler that stops with abort(401/403) is a sentence, not a user type: plain text, no page, no entry among the user types, said once.
- `NotDerivedUserTypeTest.setUpClass` — method, [line 257](../../../../tests/test_users_page.py#L257)
- `NotDerivedUserTypeTest.tearDownClass` — method, [line 263](../../../../tests/test_users_page.py#L263)
- `NotDerivedUserTypeTest.test_the_sentence_is_never_a_code_span_or_a_link` — method, [line 266](../../../../tests/test_users_page.py#L266)
- `NotDerivedUserTypeTest.test_the_condition_is_said_once_per_cell_and_line` — method, [line 271](../../../../tests/test_users_page.py#L271)
- `NotDerivedUserTypeTest.test_the_feature_row_names_the_place_and_the_condition` — method, [line 279](../../../../tests/test_users_page.py#L279)
- `NotDerivedUserTypeTest.test_every_relative_link_of_the_page_exists` — method, [line 287](../../../../tests/test_users_page.py#L287)
- `_FakeExplorer.who_sees` — method, [line 301](../../../../tests/test_users_page.py#L301)
- `_FakeExplorer.screen_terms` — method, [line 310](../../../../tests/test_users_page.py#L310)
- `ScreenNotDerivedTest` — class, [line 321](../../../../tests/test_users_page.py#L321) — A screen that only a handler with an abort(401/403) condition shows is not said to be seen by anyone.
- `ScreenNotDerivedTest.setUp` — method, [line 327](../../../../tests/test_users_page.py#L327)
- `ScreenNotDerivedTest.test_the_sentence_stands_in_place_of_anyone` — method, [line 339](../../../../tests/test_users_page.py#L339)
- `ScreenNotDerivedTest.test_a_screen_without_the_key_is_unchanged` — method, [line 349](../../../../tests/test_users_page.py#L349)
- `ScreenNotDerivedTest.test_a_layout_follows_the_screens_built_on_it` — method, [line 355](../../../../tests/test_users_page.py#L355)
- `ScreenNotDerivedTest.test_the_seen_by_line_of_a_screen_page` — method, [line 361](../../../../tests/test_users_page.py#L361)
- `ScreenNotDerivedTest.test_user_types_reached_through_several_screens` — method, [line 369](../../../../tests/test_users_page.py#L369)
- `ScreenNotDerivedTest.test_one_of_them_stops` — method, [line 376](../../../../tests/test_users_page.py#L376)
