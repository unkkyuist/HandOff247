---
generator: HandOff247
id: "file:tests/test_diagram.py"
type: File
source: "tests/test_diagram.py"
---

# `tests/test_diagram.py`

> Regression tests for the users diagram in `mermaid.py`: pages whose user type was not derived get a group of their own.

- **Class:** File — A file of the project (images and other assets are left out).
- **Language:** Python
- **Kind of file:** test
- **Lines:** 137
- **Source:** [tests/test_diagram.py](../../../../tests/test_diagram.py)

**Notes from the previous owner**

> Regression tests for the users diagram in `mermaid.py`: pages whose user type was not derived get a group of their own.

**defines** →

- `UsersMapAccessNotDerivedTest` · [tests/test_diagram.py:72](../../../../tests/test_diagram.py#L72)
- `UsersMapNewsroomTest` · [tests/test_diagram.py:127](../../../../tests/test_diagram.py#L127)

**imports** →

- [`handoff247/mermaid.py`](handoff247__mermaid.py.md) · [tests/test_diagram.py:14](../../../../tests/test_diagram.py#L14)
- [`handoff247/pipeline.py`](handoff247__pipeline.py.md) · [tests/test_diagram.py:15](../../../../tests/test_diagram.py#L15)

**is part of** ←

- [`tests`](../areas/tests.md)

## Comment in the file

Regression tests for the Mermaid diagrams (mermaid.py). *(module docstring)*

## Defined here

- `subgraphs` — function, [line 51](../../../../tests/test_diagram.py#L51) — Title of each subgraph of a rendered flowchart -> the lines inside it.
- `holding` — function, [line 67](../../../../tests/test_diagram.py#L67) — Titles of the subgraphs that hold the node of a template.
- `UsersMapAccessNotDerivedTest` — class, [line 72](../../../../tests/test_diagram.py#L72) — A screen whose only unguarded route stops on a condition is not drawn as seen by anyone.
- `UsersMapAccessNotDerivedTest.setUpClass` — method, [line 76](../../../../tests/test_diagram.py#L76)
- `UsersMapAccessNotDerivedTest.tearDownClass` — method, [line 86](../../../../tests/test_diagram.py#L86)
- `UsersMapAccessNotDerivedTest.build` — method, [line 89](../../../../tests/test_diagram.py#L89) — The users diagram, with the contract key set directly on the member screen.
- `UsersMapAccessNotDerivedTest.test_the_screen_is_not_in_the_seen_by_anyone_subgraph` — method, [line 100](../../../../tests/test_diagram.py#L100)
- `UsersMapAccessNotDerivedTest.test_a_named_role_that_also_sees_the_screen_is_still_named` — method, [line 106](../../../../tests/test_diagram.py#L106)
- `UsersMapAccessNotDerivedTest.test_an_empty_list_leaves_the_screen_under_anyone` — method, [line 112](../../../../tests/test_diagram.py#L112)
- `UsersMapAccessNotDerivedTest.test_the_diagram_stays_valid` — method, [line 117](../../../../tests/test_diagram.py#L117)
- `UsersMapNewsroomTest` — class, [line 127](../../../../tests/test_diagram.py#L127) — No feature of the newsroom fixture has such a condition, so its diagram has no such subgraph.
- `UsersMapNewsroomTest.test_no_subgraph_for_underived_user_types` — method, [line 130](../../../../tests/test_diagram.py#L130)
