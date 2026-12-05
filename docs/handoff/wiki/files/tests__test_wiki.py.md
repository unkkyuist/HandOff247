---
generator: HandOff247
id: "file:tests/test_wiki.py"
type: File
source: "tests/test_wiki.py"
---

# `tests/test_wiki.py`

> Regression tests for `wiki.py`: code spans around text that contains backticks, the wording of an `openTo` relation, and a built wiki whose pages carry no raw markup from templates and no dead links.

- **Class:** File — A file of the project (images and other assets are left out).
- **Language:** Python
- **Kind of file:** test
- **Lines:** 170
- **Source:** [tests/test_wiki.py](../../../../tests/test_wiki.py)

**Notes from the previous owner**

> Regression tests for `wiki.py`: code spans around text that contains backticks, the wording of an `openTo` relation, and a built wiki whose pages carry no raw markup from templates and no dead links.

**defines** →

- `BuiltWiki` · [tests/test_wiki.py:100](../../../../tests/test_wiki.py#L100)
- `CodeSpan` · [tests/test_wiki.py:14](../../../../tests/test_wiki.py#L14)
- `OpenTo` · [tests/test_wiki.py:28](../../../../tests/test_wiki.py#L28)

**imports** →

- [`handoff247/__init__.py`](handoff247____init__.py.md) · [tests/test_wiki.py:11](../../../../tests/test_wiki.py#L11)
- [`handoff247/build.py`](handoff247__build.py.md) · [tests/test_wiki.py:108](../../../../tests/test_wiki.py#L108)
- [`handoff247/pipeline.py`](handoff247__pipeline.py.md) · [tests/test_wiki.py:109](../../../../tests/test_wiki.py#L109)

**is part of** ←

- [`tests`](../areas/tests.md)

## Comment in the file

Tests for the wiki pages and the ontology behind them. *(module docstring)*

## Defined here

- `CodeSpan` — class, [line 14](../../../../tests/test_wiki.py#L14)
- `CodeSpan.test_plain_text_is_one_backtick_each_side` — method, [line 15](../../../../tests/test_wiki.py#L15)
- `CodeSpan.test_backtick_is_kept_not_rewritten` — method, [line 18](../../../../tests/test_wiki.py#L18)
- `CodeSpan.test_fence_is_longer_than_the_longest_run` — method, [line 24](../../../../tests/test_wiki.py#L24)
- `OpenTo` — class, [line 28](../../../../tests/test_wiki.py#L28)
- `OpenTo.test_no_check_at_all_keeps_the_plain_wording` — method, [line 35](../../../../tests/test_wiki.py#L35)
- `OpenTo.test_inline_check_is_never_called_no_role_check` — method, [line 39](../../../../tests/test_wiki.py#L39)
- `OpenTo.test_derived_user_type_is_not_qualified` — method, [line 47](../../../../tests/test_wiki.py#L47)
- `BuiltWiki` — class, [line 100](../../../../tests/test_wiki.py#L100) — The wiki of a real pack: literal markup from the screens is escaped, every relative link leads to a file, and a handler that stops with abort(401/403) is a sentence, not a user type.
- `BuiltWiki.setUpClass` — method, [line 105](../../../../tests/test_wiki.py#L105)
- `BuiltWiki.tearDownClass` — method, [line 122](../../../../tests/test_wiki.py#L122)
- `BuiltWiki.test_wiki_pages_do_not_carry_the_raw_tags` — method, [line 126](../../../../tests/test_wiki.py#L126)
- `BuiltWiki.test_the_wording_is_still_there_escaped` — method, [line 133](../../../../tests/test_wiki.py#L133)
- `BuiltWiki.test_every_relative_link_leads_to_a_file` — method, [line 139](../../../../tests/test_wiki.py#L139)
- `BuiltWiki.test_the_sentence_about_the_handler_is_not_a_user_type` — method, [line 154](../../../../tests/test_wiki.py#L154)
- `BuiltWiki.test_the_feature_page_says_it_once` — method, [line 160](../../../../tests/test_wiki.py#L160)
