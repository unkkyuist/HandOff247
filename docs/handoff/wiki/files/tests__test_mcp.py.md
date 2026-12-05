---
generator: HandOff247
id: "file:tests/test_mcp.py"
type: File
source: "tests/test_mcp.py"
---

# `tests/test_mcp.py`

> Regression tests for `mcp.py`: `handoff_write_note`, the reading tools, start-up.

- **Class:** File — A file of the project (images and other assets are left out).
- **Language:** Python
- **Kind of file:** test
- **Lines:** 257
- **Source:** [tests/test_mcp.py](../../../../tests/test_mcp.py)

**Notes from the previous owner**

> Regression tests for `mcp.py`: `handoff_write_note`, the reading tools, start-up.

**defines** →

- `ReadToolsTest` · [tests/test_mcp.py:129](../../../../tests/test_mcp.py#L129)
- `StartTest` · [tests/test_mcp.py:224](../../../../tests/test_mcp.py#L224)
- `WriteNoteTest` · [tests/test_mcp.py:57](../../../../tests/test_mcp.py#L57)

**imports** →

- [`handoff247/__init__.py`](handoff247____init__.py.md) · [tests/test_mcp.py:15](../../../../tests/test_mcp.py#L15)

**refers to** →

- [`README.md`](README.md.md) · [tests/test_mcp.py:185](../../../../tests/test_mcp.py#L185)

**is part of** ←

- [`tests`](../areas/tests.md)

## Comment in the file

Regression tests for the MCP server: argument checking, the notes-writing guarantees and protocol edge cases. *(module docstring)*

## Defined here

- `call` — function, [line 21](../../../../tests/test_mcp.py#L21)
- `text_of` — function, [line 25](../../../../tests/test_mcp.py#L25)
- `_Copy.setUp` — method, [line 32](../../../../tests/test_mcp.py#L32)
- `_Copy.write` — method, [line 42](../../../../tests/test_mcp.py#L42)
- `_Copy.ok` — method, [line 45](../../../../tests/test_mcp.py#L45)
- `_Copy.refused` — method, [line 50](../../../../tests/test_mcp.py#L50)
- `WriteNoteTest` — class, [line 57](../../../../tests/test_mcp.py#L57)
- `WriteNoteTest.test_only_a_json_true_replaces_existing_text` — method, [line 58](../../../../tests/test_mcp.py#L58)
- `WriteNoteTest.test_summarize_must_be_a_boolean` — method, [line 71](../../../../tests/test_mcp.py#L71)
- `WriteNoteTest.test_carriage_return_cannot_inject_a_heading` — method, [line 74](../../../../tests/test_mcp.py#L74)
- `WriteNoteTest.test_lf_notes_file_stays_lf` — method, [line 89](../../../../tests/test_mcp.py#L89)
- `WriteNoteTest.test_secret_shapes_are_refused` — method, [line 97](../../../../tests/test_mcp.py#L97)
- `WriteNoteTest.test_notes_naming_a_location_tool_or_format_are_accepted` — method, [line 110](../../../../tests/test_mcp.py#L110)
- `ReadToolsTest` — class, [line 129](../../../../tests/test_mcp.py#L129)
- `ReadToolsTest.setUpClass` — method, [line 131](../../../../tests/test_mcp.py#L131)
- `ReadToolsTest.refused` — method, [line 138](../../../../tests/test_mcp.py#L138)
- `ReadToolsTest.test_wrong_typed_arguments_are_tool_errors_naming_the_argument` — method, [line 143](../../../../tests/test_mcp.py#L143)
- `ReadToolsTest.test_params_that_are_not_objects_are_invalid_params` — method, [line 157](../../../../tests/test_mcp.py#L157)
- `ReadToolsTest.test_source_range_past_the_end_is_refused` — method, [line 162](../../../../tests/test_mcp.py#L162)
- `ReadToolsTest.test_page_start_past_the_end_is_refused` — method, [line 174](../../../../tests/test_mcp.py#L174)
- `ReadToolsTest.test_page_names_with_parent_segments_are_not_rewritten` — method, [line 182](../../../../tests/test_mcp.py#L182)
- `ReadToolsTest.test_non_positive_limit_is_refused` — method, [line 188](../../../../tests/test_mcp.py#L188)
- `ReadToolsTest.test_responses_are_not_answered` — method, [line 198](../../../../tests/test_mcp.py#L198)
- `ReadToolsTest.test_request_without_a_usable_method_is_an_invalid_request` — method, [line 201](../../../../tests/test_mcp.py#L201)
- `ReadToolsTest.test_resources_read_only_takes_listed_uris` — method, [line 216](../../../../tests/test_mcp.py#L216)
- `StartTest` — class, [line 224](../../../../tests/test_mcp.py#L224)
- `StartTest.run_mcp` — method, [line 227](../../../../tests/test_mcp.py#L227)
- `StartTest.test_missing_default_folder_fails_at_start` — method, [line 231](../../../../tests/test_mcp.py#L231)
- `StartTest.test_valid_or_no_default_folder_still_starts` — method, [line 238](../../../../tests/test_mcp.py#L238)
- `StartTest.test_empty_batch_is_an_invalid_request` — method, [line 244](../../../../tests/test_mcp.py#L244)
- `StartTest.test_request_without_method_gets_a_reply_on_the_stream` — method, [line 248](../../../../tests/test_mcp.py#L248)
