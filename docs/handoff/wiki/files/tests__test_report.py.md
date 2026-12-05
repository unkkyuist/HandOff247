---
generator: HandOff247
id: "file:tests/test_report.py"
type: File
source: "tests/test_report.py"
---

# `tests/test_report.py`

> The form of the standard report: every section for any project (also an empty one), one cell per column, the same tables in all three forms, well-formed HTML whose links resolve, project text that cannot become markup o…

- **Class:** File — A file of the project (images and other assets are left out).
- **Language:** Python
- **Kind of file:** test
- **Lines:** 340
- **Source:** [tests/test_report.py](../../../../tests/test_report.py)

**Notes from the previous owner**

> The form of the standard report: every section for any project (also an empty one), one cell per column, the same tables in all three forms, well-formed HTML whose links resolve, project text that cannot become markup or fill a template placeholder, a credential setting named without its value, the `report` command (formats, `--stdout`, `--fail-on`, refused `--out`) and the `handoff_report` MCP tool.

**defines** →

- `CommandTest` · [tests/test_report.py:248](../../../../tests/test_report.py#L248)
- `FindingsTest` · [tests/test_report.py:122](../../../../tests/test_report.py#L122)
- `FormTest` · [tests/test_report.py:84](../../../../tests/test_report.py#L84)
- `McpTest` · [tests/test_report.py:306](../../../../tests/test_report.py#L306)
- `RenderTest` · [tests/test_report.py:161](../../../../tests/test_report.py#L161)
- `Tags` · [tests/test_report.py:41](../../../../tests/test_report.py#L41)

**imports** →

- [`handoff247/__init__.py`](handoff247____init__.py.md) · [tests/test_report.py:18](../../../../tests/test_report.py#L18)
- [`handoff247/build.py`](handoff247__build.py.md) · [tests/test_report.py:19](../../../../tests/test_report.py#L19)
- [`handoff247/cli.py`](handoff247__cli.py.md) · [tests/test_report.py:20](../../../../tests/test_report.py#L20)
- [`handoff247/mcp.py`](handoff247__mcp.py.md) · [tests/test_report.py:21](../../../../tests/test_report.py#L21)
- [`handoff247/notes.py`](handoff247__notes.py.md) · [tests/test_report.py:22](../../../../tests/test_report.py#L22)
- [`handoff247/pipeline.py`](handoff247__pipeline.py.md) · [tests/test_report.py:23](../../../../tests/test_report.py#L23)

**refers to** →

- [`HANDOFF.notes.md`](HANDOFF.notes.md.md) · [tests/test_report.py:81](../../../../tests/test_report.py#L81)
- [`README.md`](README.md.md) · [tests/test_report.py:302](../../../../tests/test_report.py#L302)

**is part of** ←

- [`tests`](../areas/tests.md)

## Comment in the file

The standard report: fixed form, three renderings of one model, the command and the MCP tool. *(module docstring)*

## Defined here

- `run` — function, [line 31](../../../../tests/test_report.py#L31)
- `Tags` — class, [line 41](../../../../tests/test_report.py#L41) — Collects what a browser would see: ids, link targets, text; fails on a tag that never closes.
- `Tags.handle_starttag` — method, [line 49](../../../../tests/test_report.py#L49)
- `Tags.handle_endtag` — method, [line 58](../../../../tests/test_report.py#L58)
- `Tags.handle_data` — method, [line 64](../../../../tests/test_report.py#L64)
- `_Case.setUp` — method, [line 70](../../../../tests/test_report.py#L70)
- `_Case.copy` — method, [line 74](../../../../tests/test_report.py#L74)
- `_Case.written` — method, [line 79](../../../../tests/test_report.py#L79)
- `FormTest` — class, [line 84](../../../../tests/test_report.py#L84)
- `FormTest.test_every_section_is_present_in_the_same_order_for_any_project` — method, [line 85](../../../../tests/test_report.py#L85)
- `FormTest.test_an_empty_table_says_so_instead_of_being_left_out` — method, [line 95](../../../../tests/test_report.py#L95)
- `FormTest.test_rows_have_one_cell_per_column` — method, [line 106](../../../../tests/test_report.py#L106)
- `FormTest.test_table_ids_are_unique_within_a_section` — method, [line 114](../../../../tests/test_report.py#L114)
- `FindingsTest` — class, [line 122](../../../../tests/test_report.py#L122)
- `FindingsTest.test_open_checks_become_findings_with_fixed_ids_and_priorities` — method, [line 123](../../../../tests/test_report.py#L123)
- `FindingsTest.test_a_ready_check_is_not_a_finding` — method, [line 134](../../../../tests/test_report.py#L134)
- `FindingsTest.test_a_credential_setting_is_named_but_its_value_is_not_in_any_form` — method, [line 141](../../../../tests/test_report.py#L141)
- `FindingsTest.test_fails_compares_against_the_asked_level` — method, [line 152](../../../../tests/test_report.py#L152)
- `RenderTest` — class, [line 161](../../../../tests/test_report.py#L161)
- `RenderTest.test_the_three_forms_carry_the_same_tables` — method, [line 162](../../../../tests/test_report.py#L162)
- `RenderTest.test_html_is_well_formed_and_its_contents_links_resolve` — method, [line 179](../../../../tests/test_report.py#L179)
- `RenderTest.test_html_loads_no_script_but_the_pinned_diagram_library` — method, [line 192](../../../../tests/test_report.py#L192)
- `RenderTest.test_markdown_contents_point_at_the_headings` — method, [line 199](../../../../tests/test_report.py#L199)
- `RenderTest.test_project_text_cannot_become_markup` — method, [line 208](../../../../tests/test_report.py#L208)
- `RenderTest.test_a_placeholder_in_project_text_is_not_filled_in` — method, [line 225](../../../../tests/test_report.py#L225)
- `RenderTest.test_source_links_follow_the_link_mode` — method, [line 232](../../../../tests/test_report.py#L232)
- `RenderTest.test_only_the_asked_forms_are_written` — method, [line 242](../../../../tests/test_report.py#L242)
- `CommandTest` — class, [line 248](../../../../tests/test_report.py#L248)
- `CommandTest.test_report_writes_three_files_and_nothing_else` — method, [line 249](../../../../tests/test_report.py#L249)
- `CommandTest.test_format_selects_the_forms` — method, [line 259](../../../../tests/test_report.py#L259)
- `CommandTest.test_stdout_prints_one_form_and_writes_nothing` — method, [line 268](../../../../tests/test_report.py#L268)
- `CommandTest.test_fail_on_sets_the_exit_code` — method, [line 276](../../../../tests/test_report.py#L276)
- `CommandTest.test_report_refuses_out_equal_to_project` — method, [line 284](../../../../tests/test_report.py#L284)
- `CommandTest.test_the_pack_holds_the_report_and_says_the_same` — method, [line 291](../../../../tests/test_report.py#L291)
- `McpTest` — class, [line 306](../../../../tests/test_report.py#L306)
- `McpTest.call` — method, [line 307](../../../../tests/test_report.py#L307)
- `McpTest.test_the_tool_gives_findings_then_one_section` — method, [line 312](../../../../tests/test_report.py#L312)
- `McpTest.test_an_unknown_section_or_format_is_a_tool_error` — method, [line 325](../../../../tests/test_report.py#L325)
- `McpTest.test_the_report_is_a_page_too` — method, [line 332](../../../../tests/test_report.py#L332)
