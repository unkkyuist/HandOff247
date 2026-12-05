---
generator: HandOff247
id: "file:tests/test_cli.py"
type: File
source: "tests/test_cli.py"
---

# `tests/test_cli.py`

> Regression tests for `cli.py`: `--out` equal to the project folder, `--date` format, `trace` arguments, an unknown command.

- **Class:** File — A file of the project (images and other assets are left out).
- **Language:** Python
- **Kind of file:** test
- **Lines:** 179
- **Source:** [tests/test_cli.py](../../../../tests/test_cli.py)

**Notes from the previous owner**

> Regression tests for `cli.py`: `--out` equal to the project folder, `--date` format, `trace` arguments, an unknown command.

**defines** →

- `CliCase` · [tests/test_cli.py:34](../../../../tests/test_cli.py#L34)
- `DateTest` · [tests/test_cli.py:75](../../../../tests/test_cli.py#L75)
- `OutIsProjectTest` · [tests/test_cli.py:46](../../../../tests/test_cli.py#L46)
- `TraceArgumentsTest` · [tests/test_cli.py:98](../../../../tests/test_cli.py#L98)
- `UnknownCommandTest` · [tests/test_cli.py:154](../../../../tests/test_cli.py#L154)

**imports** →

- [`handoff247/cli.py`](handoff247__cli.py.md) · [tests/test_cli.py:17](../../../../tests/test_cli.py#L17)

**refers to** →

- [`HANDOFF.notes.md`](HANDOFF.notes.md.md) · [tests/test_cli.py:49](../../../../tests/test_cli.py#L49)
- [`README.md`](README.md.md) · [tests/test_cli.py:42](../../../../tests/test_cli.py#L42)

**is part of** ←

- [`tests`](../areas/tests.md)

## Comment in the file

Command line behaviour: arguments that must be refused, and option order for trace. *(module docstring)*

## Defined here

- `run` — function, [line 23](../../../../tests/test_cli.py#L23) — Return (exit code, stdout, stderr); an argparse exit is reported as its code.
- `CliCase` — class, [line 34](../../../../tests/test_cli.py#L34)
- `CliCase.setUp` — method, [line 35](../../../../tests/test_cli.py#L35)
- `CliCase.project` — method, [line 39](../../../../tests/test_cli.py#L39)
- `OutIsProjectTest` — class, [line 46](../../../../tests/test_cli.py#L46)
- `OutIsProjectTest.assert_untouched` — method, [line 47](../../../../tests/test_cli.py#L47)
- `OutIsProjectTest.test_build_refuses_out_equal_to_project` — method, [line 52](../../../../tests/test_cli.py#L52)
- `OutIsProjectTest.test_go_refuses_out_equal_to_project` — method, [line 59](../../../../tests/test_cli.py#L59)
- `OutIsProjectTest.test_sub_folder_is_still_allowed` — method, [line 67](../../../../tests/test_cli.py#L67)
- `DateTest` — class, [line 75](../../../../tests/test_cli.py#L75)
- `DateTest.test_build_rejects_text_that_is_not_a_date` — method, [line 76](../../../../tests/test_cli.py#L76)
- `DateTest.test_go_rejects_text_that_is_not_a_date` — method, [line 84](../../../../tests/test_cli.py#L84)
- `DateTest.test_iso_date_is_printed` — method, [line 91](../../../../tests/test_cli.py#L91)
- `TraceArgumentsTest` — class, [line 98](../../../../tests/test_cli.py#L98)
- `TraceArgumentsTest.test_option_before_the_words` — method, [line 101](../../../../tests/test_cli.py#L101)
- `TraceArgumentsTest.test_stray_arguments_are_still_refused` — method, [line 108](../../../../tests/test_cli.py#L108)
- `TraceArgumentsTest.test_unknown_user_with_words_is_an_error` — method, [line 116](../../../../tests/test_cli.py#L116)
- `TraceArgumentsTest.test_limit_below_one_is_refused` — method, [line 125](../../../../tests/test_cli.py#L125)
- `TraceArgumentsTest.test_empty_question_is_an_error` — method, [line 134](../../../../tests/test_cli.py#L134)
- `TraceArgumentsTest.test_empty_question_with_user_is_the_user_flow` — method, [line 142](../../../../tests/test_cli.py#L142)
- `UnknownCommandTest` — class, [line 154](../../../../tests/test_cli.py#L154)
- `UnknownCommandTest.test_first_word_that_is_neither_command_nor_folder` — method, [line 155](../../../../tests/test_cli.py#L155)
- `UnknownCommandTest.test_explicit_go_and_existing_file_keep_the_plain_message` — method, [line 165](../../../../tests/test_cli.py#L165)
