---
generator: HandOff247
id: "file:tests/test_review_notes.py"
type: File
source: "tests/test_review_notes.py"
---

# `tests/test_review_notes.py`

> Regression tests from the review before 1.0: which notes `handoff_write_note` refuses as stating a secret and which ordinary notes it accepts (both lists are in the file), bytes and BOM of the notes file left as they we…

- **Class:** File — A file of the project (images and other assets are left out).
- **Language:** Python
- **Kind of file:** test
- **Lines:** 304
- **Source:** [tests/test_review_notes.py](../../../../tests/test_review_notes.py)

**Notes from the previous owner**

> Regression tests from the review before 1.0: which notes `handoff_write_note` refuses as stating a secret and which ordinary notes it accepts (both lists are in the file), bytes and BOM of the notes file left as they were, and the default of a secret-named setting kept out of the model.

**defines** →

- `SecretEnvDefaultTest` · [tests/test_review_notes.py:247](../../../../tests/test_review_notes.py#L247)
- `StatedSecretTest` · [tests/test_review_notes.py:103](../../../../tests/test_review_notes.py#L103)
- `UpdateBytesTest` · [tests/test_review_notes.py:206](../../../../tests/test_review_notes.py#L206)
- `WriteNoteBytesTest` · [tests/test_review_notes.py:128](../../../../tests/test_review_notes.py#L128)

**imports** →

- [`handoff247/__init__.py`](handoff247____init__.py.md) · [tests/test_review_notes.py:19](../../../../tests/test_review_notes.py#L19)
- [`handoff247/mermaid.py`](handoff247__mermaid.py.md) · [tests/test_review_notes.py:20](../../../../tests/test_review_notes.py#L20)
- [`handoff247/pipeline.py`](handoff247__pipeline.py.md) · [tests/test_review_notes.py:21](../../../../tests/test_review_notes.py#L21)
- [`handoff247/render_md.py`](handoff247__render_md.py.md) · [tests/test_review_notes.py:22](../../../../tests/test_review_notes.py#L22)

**is part of** ←

- [`tests`](../areas/tests.md)

## Comment in the file

Review findings about the notes file and secret-looking values: a note that states a password, key or token is refused while ordinary notes about where one is kept are accepted; writing a note or updating the notes file leaves every other line byte-identical and keeps a byte order mark; the default… *(module docstring)*

## Defined here

- `call` — function, [line 69](../../../../tests/test_review_notes.py#L69)
- `text_of` — function, [line 73](../../../../tests/test_review_notes.py#L73)
- `lone_lf` — function, [line 77](../../../../tests/test_review_notes.py#L77)
- `_Copy.setUp` — method, [line 84](../../../../tests/test_review_notes.py#L84)
- `_Copy.write` — method, [line 95](../../../../tests/test_review_notes.py#L95)
- `_Copy.ok` — method, [line 98](../../../../tests/test_review_notes.py#L98)
- `StatedSecretTest` — class, [line 103](../../../../tests/test_review_notes.py#L103)
- `StatedSecretTest.test_a_note_that_states_a_secret_is_refused` — method, [line 104](../../../../tests/test_review_notes.py#L104)
- `StatedSecretTest.test_an_ordinary_note_about_a_secret_is_accepted` — method, [line 115](../../../../tests/test_review_notes.py#L115)
- `StatedSecretTest.test_the_rule_itself` — method, [line 121](../../../../tests/test_review_notes.py#L121)
- `WriteNoteBytesTest` — class, [line 128](../../../../tests/test_review_notes.py#L128)
- `WriteNoteBytesTest.assert_lines_kept` — method, [line 129](../../../../tests/test_review_notes.py#L129) — Every line of the old file outside the body of ``heading`` is in the new file, in order, with the bytes (line ending included) it had.
- `WriteNoteBytesTest.test_mixed_line_endings_stay_as_they_are` — method, [line 144](../../../../tests/test_review_notes.py#L144)
- `WriteNoteBytesTest.test_note_under_a_crlf_heading_of_a_mixed_file_uses_crlf` — method, [line 158](../../../../tests/test_review_notes.py#L158)
- `WriteNoteBytesTest.test_byte_order_mark_is_kept` — method, [line 171](../../../../tests/test_review_notes.py#L171)
- `WriteNoteBytesTest.test_crlf_file_stays_crlf` — method, [line 182](../../../../tests/test_review_notes.py#L182)
- `WriteNoteBytesTest.test_file_keeps_its_last_newline_and_a_new_heading_goes_to_the_end` — method, [line 192](../../../../tests/test_review_notes.py#L192)
- `UpdateBytesTest` — class, [line 206](../../../../tests/test_review_notes.py#L206) — ``handoff247 notes`` on a notes file a person wrote.
- `UpdateBytesTest.setUp` — method, [line 209](../../../../tests/test_review_notes.py#L209)
- `UpdateBytesTest.update` — method, [line 217](../../../../tests/test_review_notes.py#L217)
- `UpdateBytesTest.test_byte_order_mark_is_kept` — method, [line 220](../../../../tests/test_review_notes.py#L220)
- `UpdateBytesTest.test_added_lines_use_the_ending_most_lines_have` — method, [line 232](../../../../tests/test_review_notes.py#L232)
- `SecretEnvDefaultTest` — class, [line 247](../../../../tests/test_review_notes.py#L247) — The literal default (or set value) of an environment variable whose name suggests a secret.
- `SecretEnvDefaultTest.setUpClass` — method, [line 251](../../../../tests/test_review_notes.py#L251)
- `SecretEnvDefaultTest.test_the_model_does_not_hold_the_value` — method, [line 268](../../../../tests/test_review_notes.py#L268)
- `SecretEnvDefaultTest.test_other_names_keep_their_values` — method, [line 275](../../../../tests/test_review_notes.py#L275)
- `SecretEnvDefaultTest.test_a_secret_name_without_a_literal_stays_empty` — method, [line 281](../../../../tests/test_review_notes.py#L281)
- `SecretEnvDefaultTest.test_running_page_and_json_do_not_print_it` — method, [line 289](../../../../tests/test_review_notes.py#L289)
