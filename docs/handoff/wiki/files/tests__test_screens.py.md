---
generator: HandOff247
id: "file:tests/test_screens.py"
type: File
source: "tests/test_screens.py"
---

# `tests/test_screens.py`

> Regression tests for `screens.py`: tokenising time on malformed templates, HTML entities in labels.

- **Class:** File — A file of the project (images and other assets are left out).
- **Language:** Python
- **Kind of file:** test
- **Lines:** 75
- **Source:** [tests/test_screens.py](../../../../tests/test_screens.py)

**Notes from the previous owner**

> Regression tests for `screens.py`: tokenising time on malformed templates, HTML entities in labels.

**defines** →

- `Entities` · [tests/test_screens.py:48](../../../../tests/test_screens.py#L48)
- `TokenTime` · [tests/test_screens.py:24](../../../../tests/test_screens.py#L24)

**imports** →

- [`handoff247/__init__.py`](handoff247____init__.py.md) · [tests/test_screens.py:11](../../../../tests/test_screens.py#L11)
- [`handoff247/model.py`](handoff247__model.py.md) · [tests/test_screens.py:12](../../../../tests/test_screens.py#L12)

**refers to** →

- [`handoff247/screens.py`](handoff247__screens.py.md) · [tests/test_screens.py:1](../../../../tests/test_screens.py#L1)

**is part of** ←

- [`tests`](../areas/tests.md)

## Comment in the file

Regression tests for handoff247/screens.py: template tokenising and on-screen wording. *(module docstring)*

## Defined here

- `parse` — function, [line 15](../../../../tests/test_screens.py#L15)
- `terms` — function, [line 20](../../../../tests/test_screens.py#L20)
- `TokenTime` — class, [line 24](../../../../tests/test_screens.py#L24) — A minified or malformed template must not stall the build.
- `TokenTime.test_unclosed_statement_and_expression_are_not_quadratic` — method, [line 27](../../../../tests/test_screens.py#L27)
- `TokenTime.test_whitespace_control_statements_still_parse` — method, [line 34](../../../../tests/test_screens.py#L34)
- `TokenTime.test_condition_and_literal_survive_padding` — method, [line 40](../../../../tests/test_screens.py#L40)
- `Entities` — class, [line 48](../../../../tests/test_screens.py#L48) — A term is the wording the application's user reads, so markup entities are decoded.
- `Entities.test_literal_markup_text_is_decoded` — method, [line 51](../../../../tests/test_screens.py#L51)
- `Entities.test_visible_attribute_values_are_decoded` — method, [line 60](../../../../tests/test_screens.py#L60)
- `Entities.test_string_literal_in_expression_stays_as_written` — method, [line 68](../../../../tests/test_screens.py#L68)
