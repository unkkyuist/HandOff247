---
generator: HandOff247
id: "file:tests/test_pages.py"
type: File
source: "tests/test_pages.py"
---

# `tests/test_pages.py`

> Regression tests for the rendered pages: dead code in the renderers, vendored files kept out of the reading order, the line that says their dispatch tables were not analysed.

- **Class:** File — A file of the project (images and other assets are left out).
- **Language:** Python
- **Kind of file:** test
- **Lines:** 135
- **Source:** [tests/test_pages.py](../../../../tests/test_pages.py)

**Notes from the previous owner**

> Regression tests for the rendered pages: dead code in the renderers, vendored files kept out of the reading order, the line that says their dispatch tables were not analysed.

**defines** →

- `DeadCodeTests` · [tests/test_pages.py:58](../../../../tests/test_pages.py#L58)
- `VendoredLibraryTests` · [tests/test_pages.py:83](../../../../tests/test_pages.py#L83)

**imports** →

- [`handoff247/__init__.py`](handoff247____init__.py.md) · [tests/test_pages.py:14](../../../../tests/test_pages.py#L14)
- [`handoff247/build.py`](handoff247__build.py.md) · [tests/test_pages.py:15](../../../../tests/test_pages.py#L15)
- [`handoff247/pipeline.py`](handoff247__pipeline.py.md) · [tests/test_pages.py:16](../../../../tests/test_pages.py#L16)

**refers to** →

- [`HANDOFF.notes.md`](HANDOFF.notes.md.md) · [tests/test_pages.py:101](../../../../tests/test_pages.py#L101)
- [`README.md`](README.md.md) · [tests/test_pages.py:117](../../../../tests/test_pages.py#L117)
- [`handoff247/build.py`](handoff247__build.py.md) · [tests/test_pages.py:18](../../../../tests/test_pages.py#L18)
- [`handoff247/labels.py`](handoff247__labels.py.md) · [tests/test_pages.py:18](../../../../tests/test_pages.py#L18)
- [`handoff247/mermaid.py`](handoff247__mermaid.py.md) · [tests/test_pages.py:18](../../../../tests/test_pages.py#L18)
- [`handoff247/render_md.py`](handoff247__render_md.py.md) · [tests/test_pages.py:18](../../../../tests/test_pages.py#L18)

**is part of** ←

- [`tests`](../areas/tests.md)

## Comment in the file

Tests for the page renderers (Markdown, Mermaid, labels, pack build). *(module docstring)*

## Defined here

- `DeadCodeTests` — class, [line 58](../../../../tests/test_pages.py#L58)
- `DeadCodeTests.test_page_modules_have_no_unused_imports` — method, [line 59](../../../../tests/test_pages.py#L59)
- `DeadCodeTests.test_page_modules_do_not_compute_and_drop_values` — method, [line 64](../../../../tests/test_pages.py#L64)
- `VendoredLibraryTests` — class, [line 83](../../../../tests/test_pages.py#L83) — A banner-carrying library under static/ is third-party code: not a file to read first, and the dispatch tables left out of the operations are said to be left out.
- `VendoredLibraryTests.setUpClass` — method, [line 88](../../../../tests/test_pages.py#L88)
- `VendoredLibraryTests.tearDownClass` — method, [line 106](../../../../tests/test_pages.py#L106)
- `VendoredLibraryTests.test_the_synthetic_library_is_tagged_and_its_table_is_left_out` — method, [line 109](../../../../tests/test_pages.py#L109)
- `VendoredLibraryTests.test_reading_order_skips_vendored_files` — method, [line 115](../../../../tests/test_pages.py#L115)
- `VendoredLibraryTests.test_readme_says_vendored_dispatch_tables_were_not_analysed` — method, [line 122](../../../../tests/test_pages.py#L122)
- `VendoredLibraryTests.test_project_without_the_key_builds_and_says_nothing` — method, [line 127](../../../../tests/test_pages.py#L127)
