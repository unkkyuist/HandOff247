---
generator: HandOff247
id: "file:tests/test_leaving.py"
type: File
source: "tests/test_leaving.py"
---

# `tests/test_leaving.py`

> Regression tests for `leaving.py`: line endings of the notes file, host names that occur only in data files.

- **Class:** File — A file of the project (images and other assets are left out).
- **Language:** Python
- **Kind of file:** test
- **Lines:** 134
- **Source:** [tests/test_leaving.py](../../../../tests/test_leaving.py)

**Notes from the previous owner**

> Regression tests for `leaving.py`: line endings of the notes file, host names that occur only in data files.

**defines** →

- `DataFileHostTests` · [tests/test_leaving.py:66](../../../../tests/test_leaving.py#L66)
- `NotesLineEndingTests` · [tests/test_leaving.py:21](../../../../tests/test_leaving.py#L21)

**imports** →

- [`handoff247/__init__.py`](handoff247____init__.py.md) · [tests/test_leaving.py:14](../../../../tests/test_leaving.py#L14)
- [`handoff247/pipeline.py`](handoff247__pipeline.py.md) · [tests/test_leaving.py:15](../../../../tests/test_leaving.py#L15)
- [`handoff247/render_md.py`](handoff247__render_md.py.md) · [tests/test_leaving.py:92](../../../../tests/test_leaving.py#L92)

**refers to** →

- [`HANDOFF.notes.md`](HANDOFF.notes.md.md) · [tests/test_leaving.py:30](../../../../tests/test_leaving.py#L30)
- [`README.md`](README.md.md) · [tests/test_leaving.py:79](../../../../tests/test_leaving.py#L79)

**mentions** →

- [`api.widget-maker.org`](../hosts.md) · [tests/test_leaving.py:80](../../../../tests/test_leaving.py#L80)
- [`cdn.alpha-feed.net`](../hosts.md) · [tests/test_leaving.py:84](../../../../tests/test_leaving.py#L84)
- [`docs.widget-maker.org`](../hosts.md) · [tests/test_leaving.py:79](../../../../tests/test_leaving.py#L79)
- [`gamma-feed.io`](../hosts.md) · [tests/test_leaving.py:88](../../../../tests/test_leaving.py#L88)
- [`news.beta-feed.net`](../hosts.md) · [tests/test_leaving.py:85](../../../../tests/test_leaving.py#L85)

**is part of** ←

- [`tests`](../areas/tests.md)

## Comment in the file

Regression tests for the notes file the folder command writes into the project. *(module docstring)*

## Defined here

- `NotesLineEndingTests` — class, [line 21](../../../../tests/test_leaving.py#L21) — The notes file is the one file written into the analysed project: keep its line endings.
- `NotesLineEndingTests.setUp` — method, [line 24](../../../../tests/test_leaving.py#L24)
- `NotesLineEndingTests.test_new_notes_file_uses_lf` — method, [line 32](../../../../tests/test_leaving.py#L32)
- `NotesLineEndingTests.test_lf_notes_file_stays_lf` — method, [line 38](../../../../tests/test_leaving.py#L38)
- `NotesLineEndingTests.test_crlf_notes_file_stays_crlf` — method, [line 47](../../../../tests/test_leaving.py#L47)
- `NotesLineEndingTests.test_unchanged_notes_file_is_not_rewritten` — method, [line 58](../../../../tests/test_leaving.py#L58)
- `DataFileHostTests` — class, [line 66](../../../../tests/test_leaving.py#L66) — Host names that occur only in data files are counted, not listed as external hosts.
- `DataFileHostTests.setUp` — method, [line 69](../../../../tests/test_leaving.py#L69)
- `DataFileHostTests.test_hosts_only_in_data_files_are_counted_not_listed` — method, [line 95](../../../../tests/test_leaving.py#L95)
- `DataFileHostTests.test_count_is_shown_when_no_host_is_listed` — method, [line 113](../../../../tests/test_leaving.py#L113)
- `DataFileHostTests.test_no_data_files_means_no_extra_key_and_no_line` — method, [line 124](../../../../tests/test_leaving.py#L124)
