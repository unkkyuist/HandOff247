---
generator: HandOff247
id: "file:tests/test_handlers.py"
type: File
source: "tests/test_handlers.py"
---

# `tests/test_handlers.py`

> Regression tests for `handlers.py` on small synthetic handlers: secret-looking literals that must not reach the pack (SQL, conditions, raised errors, call texts), which checks inside a handler name a user type and which…

- **Class:** File — A file of the project (images and other assets are left out).
- **Language:** Python
- **Kind of file:** test
- **Lines:** 458
- **Source:** [tests/test_handlers.py](../../../../tests/test_handlers.py)

**Notes from the previous owner**

> Regression tests for `handlers.py` on small synthetic handlers: secret-looking literals that must not reach the pack (SQL, conditions, raised errors, call texts), which checks inside a handler name a user type and which do not, SQL built at run time.

**defines** →

- `HandlerTests` · [tests/test_handlers.py:127](../../../../tests/test_handlers.py#L127)
- `ReviewedSeamTests` · [tests/test_handlers.py:354](../../../../tests/test_handlers.py#L354)

**imports** →

- [`handoff247/cli.py`](handoff247__cli.py.md) · [tests/test_handlers.py:16](../../../../tests/test_handlers.py#L16)
- [`handoff247/handlers.py`](handoff247__handlers.py.md) · [tests/test_handlers.py:17](../../../../tests/test_handlers.py#L17)
- [`handoff247/pipeline.py`](handoff247__pipeline.py.md) · [tests/test_handlers.py:18](../../../../tests/test_handlers.py#L18)

**refers to** →

- [`handoff247/handlers.py`](handoff247__handlers.py.md) · [tests/test_handlers.py:1](../../../../tests/test_handlers.py#L1)

**is part of** ←

- [`tests`](../areas/tests.md)

## Comment in the file

Regression tests for handoff247/handlers.py: secret values, inline role checks, SQL built at run time. *(module docstring)*

## Defined here

- `HandlerTests` — class, [line 127](../../../../tests/test_handlers.py#L127)
- `HandlerTests.setUpClass` — method, [line 129](../../../../tests/test_handlers.py#L129)
- `HandlerTests.tearDownClass` — method, [line 143](../../../../tests/test_handlers.py#L143)
- `HandlerTests.feature` — method, [line 146](../../../../tests/test_handlers.py#L146)
- `HandlerTests.effects` — method, [line 149](../../../../tests/test_handlers.py#L149)
- `HandlerTests.test_secret_literals_are_not_copied_into_the_pack` — method, [line 153](../../../../tests/test_handlers.py#L153)
- `HandlerTests.test_sql_on_a_secret_column_keeps_the_table_but_not_the_value` — method, [line 161](../../../../tests/test_handlers.py#L161)
- `HandlerTests.test_state_values_of_other_columns_are_unchanged` — method, [line 172](../../../../tests/test_handlers.py#L172)
- `HandlerTests.test_condition_on_a_secret_keeps_the_location_but_not_the_literal` — method, [line 183](../../../../tests/test_handlers.py#L183)
- `HandlerTests.test_call_text_naming_a_secret_keeps_its_shape_but_no_literal` — method, [line 194](../../../../tests/test_handlers.py#L194)
- `HandlerTests.test_method_view_methods_are_followed_and_told_apart_by_line` — method, [line 216](../../../../tests/test_handlers.py#L216)
- `HandlerTests.test_dynamic_sql_carries_its_verb_and_no_table` — method, [line 231](../../../../tests/test_handlers.py#L231)
- `HandlerTests.test_inline_role_check_names_the_user_type` — method, [line 239](../../../../tests/test_handlers.py#L239)
- `HandlerTests.test_other_inline_checks_do_not_name_a_user_type` — method, [line 246](../../../../tests/test_handlers.py#L246)
- `ReviewedSeamTests` — class, [line 354](../../../../tests/test_handlers.py#L354) — Problems reviewers reproduced in the first two rounds of fixes; every one goes through a real pack build.
- `ReviewedSeamTests.setUpClass` — method, [line 358](../../../../tests/test_handlers.py#L358)
- `ReviewedSeamTests.tearDownClass` — method, [line 371](../../../../tests/test_handlers.py#L371)
- `ReviewedSeamTests.feature` — method, [line 374](../../../../tests/test_handlers.py#L374)
- `ReviewedSeamTests.access` — method, [line 377](../../../../tests/test_handlers.py#L377)
- `ReviewedSeamTests.effects` — method, [line 380](../../../../tests/test_handlers.py#L380)
- `ReviewedSeamTests.line` — method, [line 383](../../../../tests/test_handlers.py#L383)
- `ReviewedSeamTests.test_role_check_after_an_early_return_names_no_user_type` — method, [line 387](../../../../tests/test_handlers.py#L387)
- `ReviewedSeamTests.test_role_check_after_statements_that_cannot_leave_still_names_the_user_type` — method, [line 399](../../../../tests/test_handlers.py#L399)
- `ReviewedSeamTests.test_role_of_another_object_names_no_user_type` — method, [line 407](../../../../tests/test_handlers.py#L407)
- `ReviewedSeamTests.test_role_of_the_signed_in_user_still_names_the_user_type` — method, [line 416](../../../../tests/test_handlers.py#L416)
- `ReviewedSeamTests.test_secret_literals_in_conditions_and_raises_are_not_copied_into_the_pack` — method, [line 421](../../../../tests/test_handlers.py#L421)
- `ReviewedSeamTests.test_condition_naming_a_secret_keeps_lookup_keys_only` — method, [line 429](../../../../tests/test_handlers.py#L429)
- `ReviewedSeamTests.test_constant_head_of_dynamic_sql_is_listed_only_with_a_table` — method, [line 447](../../../../tests/test_handlers.py#L447)
