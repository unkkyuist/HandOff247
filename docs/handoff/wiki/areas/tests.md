---
generator: HandOff247
id: "area:tests"
type: Area
---

# `tests`

> `test_handoff.py`, one regression test file per module (`test_handlers.py`, `test_screens.py`, `test_analyzers.py`, `test_journeys.py`, `test_explore.py`, `test_cli.py`, `test_mcp.py`, `test_viewer.py`, `test_users_page…

- **Class:** Area — A top-level folder of the project.
- **Files:** 21

**Notes from the previous owner**

> `test_handoff.py`, one regression test file per module (`test_handlers.py`, `test_screens.py`, `test_analyzers.py`, `test_journeys.py`, `test_explore.py`, `test_cli.py`, `test_mcp.py`, `test_viewer.py`, `test_users_page.py`, `test_pages.py`, `test_leaving.py`, `test_notes.py`, `test_wiki.py`, `test_ontology.py`, `test_diagram.py`) and two fixtures. The regression tests build small synthetic projects in a temporary folder; most go through the whole pipeline or a real pack build, so that a change on one side of two modules is caught on the other. There is no `__init__.py`, so run them with `python -m unittest discover -s tests`. `fixtures/newsroom` is a small Flask application with three user types (author, editor, anyone) used by `UserContextTests`: one user type's action, the code, the data and upload it changes, the next user type's follow-up and the public page are asserted end to end, and the lines the analysis points at are checked in the fixture's files. `fixtures/mini`, a small fake app (C# + JS + Python + PowerShell + batch) wired the same way as PlayBookOS: three modes, one dispatch switch, HTTP route, MCP tools, launch scripts. Every connection type the tool claims to detect has an assertion here.

**contains** →

- [`tests/test_analyzers.py`](../files/tests__test_analyzers.py.md)
- [`tests/test_cli.py`](../files/tests__test_cli.py.md)
- [`tests/test_diagram.py`](../files/tests__test_diagram.py.md)
- [`tests/test_explore.py`](../files/tests__test_explore.py.md)
- [`tests/test_handlers.py`](../files/tests__test_handlers.py.md)
- [`tests/test_handoff.py`](../files/tests__test_handoff.py.md)
- [`tests/test_journeys.py`](../files/tests__test_journeys.py.md)
- [`tests/test_leaving.py`](../files/tests__test_leaving.py.md)
- [`tests/test_mcp.py`](../files/tests__test_mcp.py.md)
- [`tests/test_notes.py`](../files/tests__test_notes.py.md)
- [`tests/test_ontology.py`](../files/tests__test_ontology.py.md)
- [`tests/test_pages.py`](../files/tests__test_pages.py.md)
- [`tests/test_report.py`](../files/tests__test_report.py.md)
- [`tests/test_review_handlers.py`](../files/tests__test_review_handlers.py.md)
- [`tests/test_review_notes.py`](../files/tests__test_review_notes.py.md)
- [`tests/test_review_pages.py`](../files/tests__test_review_pages.py.md)
- [`tests/test_review_routes.py`](../files/tests__test_review_routes.py.md)
- [`tests/test_screens.py`](../files/tests__test_screens.py.md)
- [`tests/test_users_page.py`](../files/tests__test_users_page.py.md)
- [`tests/test_viewer.py`](../files/tests__test_viewer.py.md)
- [`tests/test_wiki.py`](../files/tests__test_wiki.py.md)

**is part of** ←

- [HandOff247](../overview.md)
