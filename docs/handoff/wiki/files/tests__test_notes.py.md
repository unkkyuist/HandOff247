---
generator: HandOff247
id: "file:tests/test_notes.py"
type: File
source: "tests/test_notes.py"
---

# `tests/test_notes.py`

> Regression tests for `notes.py`: every existing byte of an LF, CRLF or mixed notes file is kept when headings are added.

- **Class:** File — A file of the project (images and other assets are left out).
- **Language:** Python
- **Kind of file:** test
- **Lines:** 143
- **Source:** [tests/test_notes.py](../../../../tests/test_notes.py)

**Notes from the previous owner**

> Regression tests for `notes.py`: every existing byte of an LF, CRLF or mixed notes file is kept when headings are added.

**defines** →

- `NotesLineEndingTests` · [tests/test_notes.py:30](../../../../tests/test_notes.py#L30)

**imports** →

- [`handoff247/__init__.py`](handoff247____init__.py.md) · [tests/test_notes.py:14](../../../../tests/test_notes.py#L14)
- [`handoff247/cli.py`](handoff247__cli.py.md) · [tests/test_notes.py:15](../../../../tests/test_notes.py#L15)
- [`handoff247/pipeline.py`](handoff247__pipeline.py.md) · [tests/test_notes.py:16](../../../../tests/test_notes.py#L16)

**refers to** →

- [`HANDOFF.notes.md`](HANDOFF.notes.md.md) · [tests/test_notes.py:40](../../../../tests/test_notes.py#L40)

**is part of** ←

- [`tests`](../areas/tests.md)

## Comment in the file

The notes file belongs to a person: updating it only adds, byte for byte. *(module docstring)*

## Defined here

- `lone_lf` — function, [line 26](../../../../tests/test_notes.py#L26)
- `NotesLineEndingTests` — class, [line 30](../../../../tests/test_notes.py#L30)
- `NotesLineEndingTests.setUp` — method, [line 31](../../../../tests/test_notes.py#L31)
- `NotesLineEndingTests.tearDown` — method, [line 42](../../../../tests/test_notes.py#L42)
- `NotesLineEndingTests.write` — method, [line 45](../../../../tests/test_notes.py#L45)
- `NotesLineEndingTests.update` — method, [line 51](../../../../tests/test_notes.py#L51)
- `NotesLineEndingTests.assert_only_insertions` — method, [line 54](../../../../tests/test_notes.py#L54) — Every old line is still there, in order, with the bytes (line ending included) it had.
- `NotesLineEndingTests.check_added` — method, [line 67](../../../../tests/test_notes.py#L67)
- `NotesLineEndingTests.test_lf_file_keeps_every_byte` — method, [line 73](../../../../tests/test_notes.py#L73)
- `NotesLineEndingTests.test_crlf_file_keeps_every_byte` — method, [line 85](../../../../tests/test_notes.py#L85)
- `NotesLineEndingTests.test_mixed_file_keeps_every_byte` — method, [line 98](../../../../tests/test_notes.py#L98)
- `NotesLineEndingTests.test_mixed_file_with_the_table_last` — method, [line 114](../../../../tests/test_notes.py#L114)
- `NotesLineEndingTests.test_byte_order_mark` — method, [line 127](../../../../tests/test_notes.py#L127)
