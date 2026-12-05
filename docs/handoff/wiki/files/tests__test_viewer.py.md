---
generator: HandOff247
id: "file:tests/test_viewer.py"
type: File
source: "tests/test_viewer.py"
---

# `tests/test_viewer.py`

> Regression tests for the data block embedded in `index.html`.

- **Class:** File — A file of the project (images and other assets are left out).
- **Language:** Python
- **Kind of file:** test
- **Lines:** 177
- **Source:** [tests/test_viewer.py](../../../../tests/test_viewer.py)

**Notes from the previous owner**

> Regression tests for the data block embedded in `index.html`.
>
> <!-- added by HandOff247 for new items -->

**defines** →

- `ViewerDataBlockTests` · [tests/test_viewer.py:25](../../../../tests/test_viewer.py#L25)
- `ViewerInlineCheckTests` · [tests/test_viewer.py:88](../../../../tests/test_viewer.py#L88)

**imports** →

- [`handoff247/cli.py`](handoff247__cli.py.md) · [tests/test_viewer.py:16](../../../../tests/test_viewer.py#L16)

**is part of** ←

- [`tests`](../areas/tests.md)

## Comment in the file

The single-file viewer (index.html) must open whatever text the analysed project contains. *(module docstring)*

## Defined here

- `ViewerDataBlockTests` — class, [line 25](../../../../tests/test_viewer.py#L25)
- `ViewerDataBlockTests.setUpClass` — method, [line 27](../../../../tests/test_viewer.py#L27)
- `ViewerDataBlockTests.tearDownClass` — method, [line 43](../../../../tests/test_viewer.py#L43)
- `ViewerDataBlockTests.test_data_block_cannot_open_a_comment_or_a_script` — method, [line 46](../../../../tests/test_viewer.py#L46)
- `ViewerDataBlockTests.test_data_block_still_carries_the_project_text_unchanged` — method, [line 55](../../../../tests/test_viewer.py#L55)
- `ViewerDataBlockTests.test_viewer_script_follows_the_data_block` — method, [line 60](../../../../tests/test_viewer.py#L60)
- `ViewerInlineCheckTests` — class, [line 88](../../../../tests/test_viewer.py#L88) — A handler that stops with abort(403) on a condition no user type was derived from: the viewer's own "anyone" chip (Search tab, words on the screens) must carry the qualification.
- `ViewerInlineCheckTests.setUpClass` — method, [line 93](../../../../tests/test_viewer.py#L93)
- `ViewerInlineCheckTests.tearDownClass` — method, [line 112](../../../../tests/test_viewer.py#L112)
- `ViewerInlineCheckTests.term` — method, [line 115](../../../../tests/test_viewer.py#L115)
- `ViewerInlineCheckTests.test_the_pipeline_marks_the_handler_condition` — method, [line 120](../../../../tests/test_viewer.py#L120)
- `ViewerInlineCheckTests.test_viewer_embeds_the_inline_checks` — method, [line 127](../../../../tests/test_viewer.py#L127)
- `ViewerInlineCheckTests.test_term_on_that_screen_names_the_feature_and_stays_listed` — method, [line 130](../../../../tests/test_viewer.py#L130)
- `ViewerInlineCheckTests.test_viewer_script_carries_the_qualification` — method, [line 136](../../../../tests/test_viewer.py#L136)
- `ViewerInlineCheckTests.test_viewer_script_is_valid_javascript` — method, [line 142](../../../../tests/test_viewer.py#L142)
- `ViewerInlineCheckTests.test_the_note_names_the_place_and_escapes_it` — method, [line 154](../../../../tests/test_viewer.py#L154)
