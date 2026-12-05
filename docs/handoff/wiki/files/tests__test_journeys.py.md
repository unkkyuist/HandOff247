---
generator: HandOff247
id: "file:tests/test_journeys.py"
type: File
source: "tests/test_journeys.py"
---

# `tests/test_journeys.py`

> Regression tests for `journeys.py`: template names that differ only in letter case, checks inside a handler, SQL built at run time, pages reached only through a handler whose check was not read, routes on a blueprint re…

- **Class:** File — A file of the project (images and other assets are left out).
- **Language:** Python
- **Kind of file:** test
- **Lines:** 349
- **Source:** [tests/test_journeys.py](../../../../tests/test_journeys.py)

**Notes from the previous owner**

> Regression tests for `journeys.py`: template names that differ only in letter case, checks inside a handler, SQL built at run time, pages reached only through a handler whose check was not read, routes on a blueprint registered in another file.

**defines** →

- `InlineCheckAndRunTimeSqlTests` · [tests/test_journeys.py:105](../../../../tests/test_journeys.py#L105)
- `ScreenAccessNotDerivedTests` · [tests/test_journeys.py:196](../../../../tests/test_journeys.py#L196)
- `TemplateLetterCaseTests` · [tests/test_journeys.py:36](../../../../tests/test_journeys.py#L36)
- `UndeterminedUrlPrefixTests` · [tests/test_journeys.py:297](../../../../tests/test_journeys.py#L297)

**imports** →

- [`handoff247/pipeline.py`](handoff247__pipeline.py.md) · [tests/test_journeys.py:13](../../../../tests/test_journeys.py#L13)

**is part of** ←

- [`tests`](../areas/tests.md)

## Comment in the file

Regression tests for the journeys model. *(module docstring)*

## Defined here

- `TemplateLetterCaseTests` — class, [line 36](../../../../tests/test_journeys.py#L36)
- `TemplateLetterCaseTests.setUpClass` — method, [line 38](../../../../tests/test_journeys.py#L38)
- `TemplateLetterCaseTests.tearDownClass` — method, [line 52](../../../../tests/test_journeys.py#L52)
- `TemplateLetterCaseTests.gaps_for` — method, [line 55](../../../../tests/test_journeys.py#L55)
- `TemplateLetterCaseTests.test_a_name_differing_only_in_letter_case_is_named_and_stays_a_gap` — method, [line 58](../../../../tests/test_journeys.py#L58)
- `TemplateLetterCaseTests.test_an_absent_template_keeps_the_plain_wording` — method, [line 69](../../../../tests/test_journeys.py#L69)
- `TemplateLetterCaseTests.test_two_case_variants_are_ambiguous_and_keep_the_plain_wording` — method, [line 72](../../../../tests/test_journeys.py#L72)
- `TemplateLetterCaseTests.test_extends_with_a_name_differing_only_in_letter_case` — method, [line 75](../../../../tests/test_journeys.py#L75)
- `InlineCheckAndRunTimeSqlTests` — class, [line 105](../../../../tests/test_journeys.py#L105)
- `InlineCheckAndRunTimeSqlTests.setUpClass` — method, [line 107](../../../../tests/test_journeys.py#L107)
- `InlineCheckAndRunTimeSqlTests.tearDownClass` — method, [line 117](../../../../tests/test_journeys.py#L117)
- `InlineCheckAndRunTimeSqlTests.test_an_underived_inline_check_is_copied_into_the_feature` — method, [line 120](../../../../tests/test_journeys.py#L120)
- `InlineCheckAndRunTimeSqlTests.test_an_underived_inline_check_is_a_gap_with_file_and_line` — method, [line 128](../../../../tests/test_journeys.py#L128)
- `InlineCheckAndRunTimeSqlTests.test_the_verb_of_a_statement_built_at_run_time_is_passed_through` — method, [line 137](../../../../tests/test_journeys.py#L137)
- `ScreenAccessNotDerivedTests` — class, [line 196](../../../../tests/test_journeys.py#L196)
- `ScreenAccessNotDerivedTests.setUpClass` — method, [line 198](../../../../tests/test_journeys.py#L198)
- `ScreenAccessNotDerivedTests.tearDownClass` — method, [line 211](../../../../tests/test_journeys.py#L211)
- `ScreenAccessNotDerivedTests.test_the_synthetic_handlers_are_read_as_intended` — method, [line 214](../../../../tests/test_journeys.py#L214)
- `ScreenAccessNotDerivedTests.test_a_page_shown_only_behind_an_underived_check_names_the_feature` — method, [line 220](../../../../tests/test_journeys.py#L220)
- `ScreenAccessNotDerivedTests.test_a_page_shown_by_a_plain_handler_has_an_empty_list` — method, [line 225](../../../../tests/test_journeys.py#L225)
- `ScreenAccessNotDerivedTests.test_a_page_also_shown_without_any_check_has_an_empty_list` — method, [line 230](../../../../tests/test_journeys.py#L230)
- `ScreenAccessNotDerivedTests.test_a_page_behind_a_role_decorator_has_an_empty_list` — method, [line 236](../../../../tests/test_journeys.py#L236)
- `ScreenAccessNotDerivedTests.test_every_screen_carries_the_key` — method, [line 242](../../../../tests/test_journeys.py#L242)
- `UndeterminedUrlPrefixTests` — class, [line 297](../../../../tests/test_journeys.py#L297)
- `UndeterminedUrlPrefixTests.setUpClass` — method, [line 299](../../../../tests/test_journeys.py#L299)
- `UndeterminedUrlPrefixTests.tearDownClass` — method, [line 309](../../../../tests/test_journeys.py#L309)
- `UndeterminedUrlPrefixTests.prefix_gaps` — method, [line 312](../../../../tests/test_journeys.py#L312)
- `UndeterminedUrlPrefixTests.test_the_paths_are_read_as_intended` — method, [line 315](../../../../tests/test_journeys.py#L315)
- `UndeterminedUrlPrefixTests.test_an_unregistered_blueprint_with_a_constructor_prefix_is_disclosed` — method, [line 319](../../../../tests/test_journeys.py#L319)
- `UndeterminedUrlPrefixTests.test_an_unregistered_blueprint_without_a_constructor_prefix_is_disclosed` — method, [line 329](../../../../tests/test_journeys.py#L329)
- `UndeterminedUrlPrefixTests.test_a_registration_that_is_not_certain_is_disclosed_without_saying_it_was_not_found` — method, [line 336](../../../../tests/test_journeys.py#L336)
- `UndeterminedUrlPrefixTests.test_an_applied_prefix_and_a_route_on_the_application_are_not_gaps` — method, [line 343](../../../../tests/test_journeys.py#L343)
