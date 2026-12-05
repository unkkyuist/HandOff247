---
generator: HandOff247
id: "file:tests/test_review_pages.py"
type: File
source: "tests/test_review_pages.py"
---

# `tests/test_review_pages.py`

> Regression tests from the review before 1.0, pages: USERS.md for a project with routes but no screens, a gap shown on the feature it concerns (matched by file and line), and text read from the project escaped once.

- **Class:** File — A file of the project (images and other assets are left out).
- **Language:** Python
- **Kind of file:** test
- **Lines:** 288
- **Source:** [tests/test_review_pages.py](../../../../tests/test_review_pages.py)

**Notes from the previous owner**

> Regression tests from the review before 1.0, pages: USERS.md for a project with routes but no screens, a gap shown on the feature it concerns (matched by file and line), and text read from the project escaped once.

**defines** →

- `EntityTextTest` · [tests/test_review_pages.py:243](../../../../tests/test_review_pages.py#L243)
- `EscapeHelpersTest` · [tests/test_review_pages.py:224](../../../../tests/test_review_pages.py#L224)
- `FeatureGapTest` · [tests/test_review_pages.py:143](../../../../tests/test_review_pages.py#L143)
- `GapMatchTest` · [tests/test_review_pages.py:188](../../../../tests/test_review_pages.py#L188)
- `NothingFoundTest` · [tests/test_review_pages.py:131](../../../../tests/test_review_pages.py#L131)
- `RoutesWithoutScreensTest` · [tests/test_review_pages.py:92](../../../../tests/test_review_pages.py#L92)

**imports** →

- [`handoff247/__init__.py`](handoff247____init__.py.md) · [tests/test_review_pages.py:24](../../../../tests/test_review_pages.py#L24)
- [`handoff247/build.py`](handoff247__build.py.md) · [tests/test_review_pages.py:25](../../../../tests/test_review_pages.py#L25)
- [`handoff247/explore.py`](handoff247__explore.py.md) · [tests/test_review_pages.py:26](../../../../tests/test_review_pages.py#L26)
- [`handoff247/journeys.py`](handoff247__journeys.py.md) · [tests/test_review_pages.py:27](../../../../tests/test_review_pages.py#L27)
- [`handoff247/pipeline.py`](handoff247__pipeline.py.md) · [tests/test_review_pages.py:28](../../../../tests/test_review_pages.py#L28)
- [`handoff247/render_users.py`](handoff247__render_users.py.md) · [tests/test_review_pages.py:29](../../../../tests/test_review_pages.py#L29)

**is part of** ←

- [`tests`](../areas/tests.md)

## Comment in the file

Regression tests for two reviewed defects of the user-context pages. *(module docstring)*

## Defined here

- `build` — function, [line 71](../../../../tests/test_review_pages.py#L71) — Analyse a small project written into ``tmp`` and write its pack; returns (project, pages by path).
- `outside_code` — function, [line 86](../../../../tests/test_review_pages.py#L86) — The text of a Markdown page without its fenced blocks and code spans.
- `RoutesWithoutScreensTest` — class, [line 92](../../../../tests/test_review_pages.py#L92) — A project with analysed routes and no template still gets its features and gaps in USERS.md.
- `RoutesWithoutScreensTest.setUpClass` — method, [line 96](../../../../tests/test_review_pages.py#L96)
- `RoutesWithoutScreensTest.tearDownClass` — method, [line 102](../../../../tests/test_review_pages.py#L102)
- `RoutesWithoutScreensTest.test_the_model_has_what_the_test_is_about` — method, [line 105](../../../../tests/test_review_pages.py#L105)
- `RoutesWithoutScreensTest.test_the_page_does_not_claim_that_no_route_was_found` — method, [line 111](../../../../tests/test_review_pages.py#L111)
- `RoutesWithoutScreensTest.test_the_features_are_listed` — method, [line 114](../../../../tests/test_review_pages.py#L114)
- `RoutesWithoutScreensTest.test_the_prefix_gap_is_on_the_page` — method, [line 118](../../../../tests/test_review_pages.py#L118)
- `RoutesWithoutScreensTest.test_no_user_type_is_made_up` — method, [line 122](../../../../tests/test_review_pages.py#L122)
- `RoutesWithoutScreensTest.test_the_wiki_feature_page_carries_the_gap` — method, [line 126](../../../../tests/test_review_pages.py#L126)
- `NothingFoundTest` — class, [line 131](../../../../tests/test_review_pages.py#L131) — The sentence about nothing being found is kept for a project that really has nothing.
- `NothingFoundTest.test_a_library_still_gets_the_plain_statement` — method, [line 134](../../../../tests/test_review_pages.py#L134)
- `FeatureGapTest` — class, [line 143](../../../../tests/test_review_pages.py#L143) — The feature card, the wiki page and ``trace --feature`` say that the URL may start with a prefix.
- `FeatureGapTest.setUpClass` — method, [line 147](../../../../tests/test_review_pages.py#L147)
- `FeatureGapTest.tearDownClass` — method, [line 153](../../../../tests/test_review_pages.py#L153)
- `FeatureGapTest.test_the_card_lists_the_gap_under_not_verified` — method, [line 156](../../../../tests/test_review_pages.py#L156)
- `FeatureGapTest.test_trace_feature_prints_it` — method, [line 163](../../../../tests/test_review_pages.py#L163)
- `FeatureGapTest.test_the_wiki_feature_page_shows_it` — method, [line 167](../../../../tests/test_review_pages.py#L167)
- `FeatureGapTest.test_a_route_whose_prefix_was_applied_does_not_get_it` — method, [line 171](../../../../tests/test_review_pages.py#L171)
- `GapMatchTest` — class, [line 188](../../../../tests/test_review_pages.py#L188) — A gap is tied to a feature by the place of its route, never by a text that another feature shares.
- `GapMatchTest.test_colliding_routes_are_told_apart_by_file` — method, [line 193](../../../../tests/test_review_pages.py#L193)
- `GapMatchTest.test_the_same_text_at_another_line_is_not_taken` — method, [line 199](../../../../tests/test_review_pages.py#L199)
- `GapMatchTest.test_two_routes_on_one_line_each_keep_their_own` — method, [line 206](../../../../tests/test_review_pages.py#L206)
- `GapMatchTest.test_a_gap_without_a_place_belongs_to_no_feature` — method, [line 213](../../../../tests/test_review_pages.py#L213)
- `GapMatchTest.test_what_the_card_says_itself_is_not_repeated` — method, [line 217](../../../../tests/test_review_pages.py#L217)
- `EscapeHelpersTest` — class, [line 224](../../../../tests/test_review_pages.py#L224) — Project text is escaped once, where it enters a line.
- `EscapeHelpersTest.test_plain_escapes_every_ampersand` — method, [line 227](../../../../tests/test_review_pages.py#L227)
- `EscapeHelpersTest.test_neutral_escapes_entity_like_text_outside_code_spans` — method, [line 230](../../../../tests/test_review_pages.py#L230)
- `EscapeHelpersTest.test_a_cell_does_not_escape_its_parts_again` — method, [line 235](../../../../tests/test_review_pages.py#L235)
- `EscapeHelpersTest.test_a_cell_still_stops_markup_a_part_let_through` — method, [line 239](../../../../tests/test_review_pages.py#L239)
- `EntityTextTest` — class, [line 243](../../../../tests/test_review_pages.py#L243) — A title and a message that hold entity-like text read as those characters on every page.
- `EntityTextTest.setUpClass` — method, [line 247](../../../../tests/test_review_pages.py#L247)
- `EntityTextTest.tearDownClass` — method, [line 252](../../../../tests/test_review_pages.py#L252)
- `EntityTextTest.test_the_model_keeps_what_the_browser_shows` — method, [line 255](../../../../tests/test_review_pages.py#L255)
- `EntityTextTest.test_the_screen_page_shows_the_title_as_its_characters` — method, [line 259](../../../../tests/test_review_pages.py#L259)
- `EntityTextTest.test_the_index_shows_the_title_as_its_characters` — method, [line 263](../../../../tests/test_review_pages.py#L263)
- `EntityTextTest.test_the_feature_page_shows_the_message_as_its_characters` — method, [line 266](../../../../tests/test_review_pages.py#L266)
- `EntityTextTest.test_no_user_context_page_leaves_the_entities_to_the_browser` — method, [line 270](../../../../tests/test_review_pages.py#L270)
- `EntityTextTest.test_the_users_page_escapes_once` — method, [line 279](../../../../tests/test_review_pages.py#L279)
