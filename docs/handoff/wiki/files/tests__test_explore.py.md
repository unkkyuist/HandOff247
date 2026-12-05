---
generator: HandOff247
id: "file:tests/test_explore.py"
type: File
source: "tests/test_explore.py"
---

# `tests/test_explore.py`

> Regression tests for `explore.py` on the newsroom fixture and on a project of static pages.

- **Class:** File — A file of the project (images and other assets are left out).
- **Language:** Python
- **Kind of file:** test
- **Lines:** 479
- **Source:** [tests/test_explore.py](../../../../tests/test_explore.py)

**Notes from the previous owner**

> Regression tests for `explore.py` on the newsroom fixture and on a project of static pages.

**defines** →

- `CaveatWordingTests` · [tests/test_explore.py:468](../../../../tests/test_explore.py#L468)
- `InlineCheckPipelineTests` · [tests/test_explore.py:222](../../../../tests/test_explore.py#L222)
- `InlineCheckWordingTests` · [tests/test_explore.py:87](../../../../tests/test_explore.py#L87)
- `NewsroomExploreTests` · [tests/test_explore.py:21](../../../../tests/test_explore.py#L21)
- `ScreenAccessNoteTests` · [tests/test_explore.py:369](../../../../tests/test_explore.py#L369)
- `StaticPagesExploreTests` · [tests/test_explore.py:145](../../../../tests/test_explore.py#L145)

**imports** →

- [`handoff247/cli.py`](handoff247__cli.py.md) · [tests/test_explore.py:253](../../../../tests/test_explore.py#L253)
- [`handoff247/explore.py`](handoff247__explore.py.md) · [tests/test_explore.py:14](../../../../tests/test_explore.py#L14)
- [`handoff247/pipeline.py`](handoff247__pipeline.py.md) · [tests/test_explore.py:15](../../../../tests/test_explore.py#L15)

**is part of** ←

- [`tests`](../areas/tests.md)

## Comment in the file

Regression tests for the answers of ``handoff247.explore``: no statement about code that does not exist, no denial of a match that is listed right below, no pointer to a missing list. *(module docstring)*

## Defined here

- `NewsroomExploreTests` — class, [line 21](../../../../tests/test_explore.py#L21)
- `NewsroomExploreTests.setUpClass` — method, [line 23](../../../../tests/test_explore.py#L23)
- `NewsroomExploreTests.tearDownClass` — method, [line 30](../../../../tests/test_explore.py#L30)
- `NewsroomExploreTests.test_impact_line_past_end_of_file_is_an_error` — method, [line 34](../../../../tests/test_explore.py#L34)
- `NewsroomExploreTests.test_impact_unknown_symbol_is_an_error` — method, [line 39](../../../../tests/test_explore.py#L39)
- `NewsroomExploreTests.test_impact_module_level_line_is_a_gap_not_a_denial` — method, [line 44](../../../../tests/test_explore.py#L44)
- `NewsroomExploreTests.test_impact_real_handler_still_answers` — method, [line 50](../../../../tests/test_explore.py#L50)
- `NewsroomExploreTests.test_no_candidates_no_footer_about_what_the_code_does` — method, [line 59](../../../../tests/test_explore.py#L59)
- `NewsroomExploreTests.test_footer_says_where_the_check_points_are` — method, [line 65](../../../../tests/test_explore.py#L65)
- `NewsroomExploreTests.test_route_name_match_is_not_called_partial` — method, [line 72](../../../../tests/test_explore.py#L72)
- `NewsroomExploreTests.test_full_label_match_has_no_weak_match` — method, [line 80](../../../../tests/test_explore.py#L80)
- `InlineCheckWordingTests` — class, [line 87](../../../../tests/test_explore.py#L87) — A handler that stops with abort(401/403) on a condition is not worded as open to anyone.
- `InlineCheckWordingTests.setUpClass` — method, [line 91](../../../../tests/test_explore.py#L91)
- `InlineCheckWordingTests.tearDownClass` — method, [line 104](../../../../tests/test_explore.py#L104)
- `InlineCheckWordingTests.test_card_does_not_say_no_access_check_was_found` — method, [line 107](../../../../tests/test_explore.py#L107)
- `InlineCheckWordingTests.test_find_does_not_present_it_as_open_to_anyone` — method, [line 117](../../../../tests/test_explore.py#L117)
- `InlineCheckWordingTests.test_feature_stays_listed_for_the_user_type_it_was_listed_under` — method, [line 123](../../../../tests/test_explore.py#L123)
- `InlineCheckWordingTests.test_dynamic_statement_shows_its_verb_and_nothing_more` — method, [line 128](../../../../tests/test_explore.py#L128)
- `InlineCheckWordingTests.test_plain_open_feature_keeps_its_wording` — method, [line 134](../../../../tests/test_explore.py#L134)
- `StaticPagesExploreTests` — class, [line 145](../../../../tests/test_explore.py#L145) — Three static pages with the same button and no route at all.
- `StaticPagesExploreTests.setUpClass` — method, [line 149](../../../../tests/test_explore.py#L149)
- `StaticPagesExploreTests.tearDownClass` — method, [line 160](../../../../tests/test_explore.py#L160)
- `StaticPagesExploreTests.test_matched_terms_are_not_denied_and_not_repeated` — method, [line 163](../../../../tests/test_explore.py#L163)
- `StaticPagesExploreTests.test_nothing_matched_keeps_the_plain_sentence` — method, [line 175](../../../../tests/test_explore.py#L175)
- `InlineCheckPipelineTests` — class, [line 222](../../../../tests/test_explore.py#L222) — The same wording rule, with nothing set by hand: the model comes out of the real pipeline.
- `InlineCheckPipelineTests.setUpClass` — method, [line 226](../../../../tests/test_explore.py#L226)
- `InlineCheckPipelineTests.tearDownClass` — method, [line 246](../../../../tests/test_explore.py#L246)
- `InlineCheckPipelineTests.trace` — method, [line 249](../../../../tests/test_explore.py#L249)
- `InlineCheckPipelineTests.test_the_pipeline_delivers_both_sides_of_the_contract` — method, [line 260](../../../../tests/test_explore.py#L260)
- `InlineCheckPipelineTests.test_card_keeps_every_key_and_words_the_check` — method, [line 267](../../../../tests/test_explore.py#L267)
- `InlineCheckPipelineTests.test_the_screen_behind_the_check_is_not_plainly_seen_by_anyone` — method, [line 281](../../../../tests/test_explore.py#L281)
- `InlineCheckPipelineTests.test_dynamic_update_names_its_verb_and_stays_open` — method, [line 296](../../../../tests/test_explore.py#L296)
- `InlineCheckPipelineTests.test_users_qualifies_the_anyone_row` — method, [line 307](../../../../tests/test_explore.py#L307)
- `InlineCheckPipelineTests.test_user_flow_of_anyone_lists_it_with_its_qualification` — method, [line 318](../../../../tests/test_explore.py#L318)
- `InlineCheckPipelineTests.test_overview_and_impact_follow_the_rule` — method, [line 330](../../../../tests/test_explore.py#L330)
- `InlineCheckPipelineTests.test_trace_output` — method, [line 351](../../../../tests/test_explore.py#L351)
- `ScreenAccessNoteTests` — class, [line 369](../../../../tests/test_explore.py#L369) — A screen that no route shows without such a condition is not presented as seen by anyone.
- `ScreenAccessNoteTests.setUpClass` — method, [line 376](../../../../tests/test_explore.py#L376)
- `ScreenAccessNoteTests.tearDownClass` — method, [line 393](../../../../tests/test_explore.py#L393)
- `ScreenAccessNoteTests.setUp` — method, [line 396](../../../../tests/test_explore.py#L396)
- `ScreenAccessNoteTests.test_note_is_the_sentence_of_who_and_matching_names_stay` — method, [line 400](../../../../tests/test_explore.py#L400)
- `ScreenAccessNoteTests.test_the_screen_key_is_the_one_source` — method, [line 409](../../../../tests/test_explore.py#L409)
- `ScreenAccessNoteTests.test_feature_card_does_not_say_anyone_for_that_screen` — method, [line 420](../../../../tests/test_explore.py#L420)
- `ScreenAccessNoteTests.test_named_roles_are_still_shown` — method, [line 433](../../../../tests/test_explore.py#L433)
- `ScreenAccessNoteTests.test_users_and_user_flow_qualify_the_screen_and_keep_it_listed` — method, [line 442](../../../../tests/test_explore.py#L442)
- `ScreenAccessNoteTests.test_overview_impact_and_find_follow_the_screen_key` — method, [line 456](../../../../tests/test_explore.py#L456)
- `CaveatWordingTests` — class, [line 468](../../../../tests/test_explore.py#L468) — The closing sentence is printed under a Markdown heading and carried in JSON: it names neither.
- `CaveatWordingTests.test_caveat_does_not_point_to_a_json_key` — method, [line 471](../../../../tests/test_explore.py#L471)
