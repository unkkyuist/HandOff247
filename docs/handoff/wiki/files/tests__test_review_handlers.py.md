---
generator: HandOff247
id: "file:tests/test_review_handlers.py"
type: File
source: "tests/test_review_handlers.py"
---

# `tests/test_review_handlers.py`

> Regression tests from the review before 1.0, handlers and templates: which role checks name a user type and which refusals are recorded as inline checks; secret-looking values in SQL, messages, redirects, outside calls…

- **Class:** File — A file of the project (images and other assets are left out).
- **Language:** Python
- **Kind of file:** test
- **Lines:** 484
- **Source:** [tests/test_review_handlers.py](../../../../tests/test_review_handlers.py)

**Notes from the previous owner**

> Regression tests from the review before 1.0, handlers and templates: which role checks name a user type and which refusals are recorded as inline checks; secret-looking values in SQL, messages, redirects, outside calls and template conditions. Each test builds a real pack and scans every output file.

**defines** →

- `AccessTests` · [tests/test_review_handlers.py:263](../../../../tests/test_review_handlers.py#L263)
- `LeakTests` · [tests/test_review_handlers.py:356](../../../../tests/test_review_handlers.py#L356)

**imports** →

- [`handoff247/__init__.py`](handoff247____init__.py.md) · [tests/test_review_handlers.py:17](../../../../tests/test_review_handlers.py#L17)
- [`handoff247/cli.py`](handoff247__cli.py.md) · [tests/test_review_handlers.py:18](../../../../tests/test_review_handlers.py#L18)
- [`handoff247/handlers.py`](handoff247__handlers.py.md) · [tests/test_review_handlers.py:19](../../../../tests/test_review_handlers.py#L19)
- [`handoff247/model.py`](handoff247__model.py.md) · [tests/test_review_handlers.py:20](../../../../tests/test_review_handlers.py#L20)
- [`handoff247/pipeline.py`](handoff247__pipeline.py.md) · [tests/test_review_handlers.py:21](../../../../tests/test_review_handlers.py#L21)

**mentions** →

- [`hooks.slack.com`](../hosts.md) · [tests/test_review_handlers.py:452](../../../../tests/test_review_handlers.py#L452)

**is part of** ←

- [`tests`](../areas/tests.md)

## Comment in the file

Regression tests for defects a reviewer reproduced in handoff247/handlers.py and screens.py: role checks that named the wrong user type or were not seen, and secret-looking values that reached the pack. *(module docstring)*

## Defined here

- `build` — function, [line 250](../../../../tests/test_review_handlers.py#L250)
- `AccessTests` — class, [line 263](../../../../tests/test_review_handlers.py#L263) — Findings 6 to 8: which user type an inline check names, and which refusals are seen at all.
- `AccessTests.setUpClass` — method, [line 267](../../../../tests/test_review_handlers.py#L267)
- `AccessTests.tearDownClass` — method, [line 274](../../../../tests/test_review_handlers.py#L274)
- `AccessTests.access` — method, [line 277](../../../../tests/test_review_handlers.py#L277)
- `AccessTests.feature` — method, [line 280](../../../../tests/test_review_handlers.py#L280)
- `AccessTests.line` — method, [line 283](../../../../tests/test_review_handlers.py#L283)
- `AccessTests.texts` — method, [line 286](../../../../tests/test_review_handlers.py#L286)
- `AccessTests.test_role_of_a_loaded_record_names_no_user_type` — method, [line 290](../../../../tests/test_review_handlers.py#L290)
- `AccessTests.test_empty_role_name_is_not_a_user_type` — method, [line 301](../../../../tests/test_review_handlers.py#L301)
- `AccessTests.test_signed_in_user_role_still_names_the_user_type` — method, [line 309](../../../../tests/test_review_handlers.py#L309)
- `AccessTests.test_nested_refusals_are_recorded_without_a_user_type` — method, [line 314](../../../../tests/test_review_handlers.py#L314)
- `AccessTests.test_check_in_a_post_branch_under_login_required` — method, [line 325](../../../../tests/test_review_handlers.py#L325)
- `AccessTests.test_refusal_inside_an_expression_or_without_a_condition` — method, [line 332](../../../../tests/test_review_handlers.py#L332)
- `AccessTests.test_other_refusal_idioms_are_recorded` — method, [line 337](../../../../tests/test_review_handlers.py#L337)
- `AccessTests.test_raise_on_the_signed_in_users_role_names_the_user_type` — method, [line 347](../../../../tests/test_review_handlers.py#L347)
- `AccessTests.test_other_statuses_are_not_refusals` — method, [line 352](../../../../tests/test_review_handlers.py#L352)
- `LeakTests` — class, [line 356](../../../../tests/test_review_handlers.py#L356) — Findings 9 to 13: values that must not be copied, checked on the model and on every file of a built pack.
- `LeakTests.setUpClass` — method, [line 360](../../../../tests/test_review_handlers.py#L360)
- `LeakTests.tearDownClass` — method, [line 367](../../../../tests/test_review_handlers.py#L367)
- `LeakTests.effects` — method, [line 370](../../../../tests/test_review_handlers.py#L370)
- `LeakTests.test_handler_model_holds_no_marked_value` — method, [line 373](../../../../tests/test_review_handlers.py#L373)
- `LeakTests.test_built_pack_holds_no_marked_value` — method, [line 380](../../../../tests/test_review_handlers.py#L380)
- `LeakTests.test_key_value_statement_copies_no_literal` — method, [line 390](../../../../tests/test_review_handlers.py#L390)
- `LeakTests.test_placeholder_inside_a_literal_does_not_shift_the_parameters` — method, [line 403](../../../../tests/test_review_handlers.py#L403)
- `LeakTests.test_hide_quoted_leaves_no_literal` — method, [line 408](../../../../tests/test_review_handlers.py#L408)
- `LeakTests.test_dynamic_sql_text_keeps_its_shape` — method, [line 420](../../../../tests/test_review_handlers.py#L420)
- `LeakTests.test_messages_aborts_and_redirects_naming_a_secret` — method, [line 432](../../../../tests/test_review_handlers.py#L432)
- `LeakTests.test_outside_calls_copy_no_secret_value` — method, [line 447](../../../../tests/test_review_handlers.py#L447)
- `LeakTests.test_secret_word_matches_whole_identifier_words_only` — method, [line 457](../../../../tests/test_review_handlers.py#L457)
- `LeakTests.test_template_condition_naming_a_secret_copies_no_literal` — method, [line 466](../../../../tests/test_review_handlers.py#L466)
