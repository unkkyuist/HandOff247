---
generator: HandOff247
id: "file:tests/test_ontology.py"
type: File
source: "tests/test_ontology.py"
---

# `tests/test_ontology.py`

> Regression tests for `ontology.py`: every relation ends at an existing entity when a feature's user type was not derived, and that relation carries its qualifier.

- **Class:** File — A file of the project (images and other assets are left out).
- **Language:** Python
- **Kind of file:** test
- **Lines:** 246
- **Source:** [tests/test_ontology.py](../../../../tests/test_ontology.py)

**Notes from the previous owner**

> Regression tests for `ontology.py`: every relation ends at an existing entity when a feature's user type was not derived, and that relation carries its qualifier.

**defines** →

- `InlineCheckBesideOpenRouteTests` · [tests/test_ontology.py:203](../../../../tests/test_ontology.py#L203)
- `InlineCheckOnlyTests` · [tests/test_ontology.py:139](../../../../tests/test_ontology.py#L139)

**imports** →

- [`handoff247/__init__.py`](handoff247____init__.py.md) · [tests/test_ontology.py:15](../../../../tests/test_ontology.py#L15)
- [`handoff247/pipeline.py`](handoff247__pipeline.py.md) · [tests/test_ontology.py:16](../../../../tests/test_ontology.py#L16)

**is part of** ←

- [`tests`](../areas/tests.md)

## Comment in the file

Regression tests for handoff247/ontology.py: every relation joins two entities that exist, and a route whose handler stops on a condition nobody derived a user type from is not called open without saying so. *(module docstring)*

## Defined here

- `_OntologyCase.setUpClass` — method, [line 93](../../../../tests/test_ontology.py#L93)
- `_OntologyCase.tearDownClass` — method, [line 110](../../../../tests/test_ontology.py#L110)
- `_OntologyCase.rel` — method, [line 113](../../../../tests/test_ontology.py#L113)
- `_OntologyCase.check_line` — method, [line 116](../../../../tests/test_ontology.py#L116)
- `InlineCheckOnlyTests` — class, [line 139](../../../../tests/test_ontology.py#L139) — The only route without a derived user type is one that stops on a condition.
- `InlineCheckOnlyTests.test_the_synthetic_app_is_read_as_intended` — method, [line 145](../../../../tests/test_ontology.py#L145)
- `InlineCheckOnlyTests.test_every_relation_joins_two_entities` — method, [line 153](../../../../tests/test_ontology.py#L153)
- `InlineCheckOnlyTests.test_display_string_is_never_an_entity` — method, [line 156](../../../../tests/test_ontology.py#L156)
- `InlineCheckOnlyTests.test_no_routed_screen_is_called_a_file_without_a_route` — method, [line 159](../../../../tests/test_ontology.py#L159)
- `InlineCheckOnlyTests.test_open_to_of_the_checked_route_is_kept_and_qualified` — method, [line 162](../../../../tests/test_ontology.py#L162)
- `InlineCheckOnlyTests.test_open_to_of_the_role_route_is_plain` — method, [line 170](../../../../tests/test_ontology.py#L170)
- `InlineCheckOnlyTests.test_sees_through_the_checked_route_is_qualified_in_the_same_way` — method, [line 176](../../../../tests/test_ontology.py#L176)
- `InlineCheckOnlyTests.test_sees_through_the_role_route_is_plain` — method, [line 184](../../../../tests/test_ontology.py#L184)
- `InlineCheckOnlyTests.test_the_anyone_user_type_does_not_say_no_check_was_found` — method, [line 190](../../../../tests/test_ontology.py#L190)
- `InlineCheckOnlyTests.test_an_asset_seen_only_behind_the_condition_is_not_seen_by_anyone_unqualified` — method, [line 196](../../../../tests/test_ontology.py#L196)
- `InlineCheckBesideOpenRouteTests` — class, [line 203](../../../../tests/test_ontology.py#L203) — A screen an unchecked route also shows is seen by anyone without a qualifier.
- `InlineCheckBesideOpenRouteTests.test_every_relation_joins_two_entities` — method, [line 208](../../../../tests/test_ontology.py#L208)
- `InlineCheckBesideOpenRouteTests.test_display_string_is_never_an_entity` — method, [line 211](../../../../tests/test_ontology.py#L211)
- `InlineCheckBesideOpenRouteTests.test_no_routed_screen_is_called_a_file_without_a_route` — method, [line 214](../../../../tests/test_ontology.py#L214)
- `InlineCheckBesideOpenRouteTests.test_open_to_is_qualified_only_for_the_checked_routes` — method, [line 217](../../../../tests/test_ontology.py#L217)
- `InlineCheckBesideOpenRouteTests.test_a_screen_an_unchecked_route_shows_is_seen_without_qualifier` — method, [line 227](../../../../tests/test_ontology.py#L227)
- `InlineCheckBesideOpenRouteTests.test_a_screen_only_a_checked_route_shows_is_qualified` — method, [line 233](../../../../tests/test_ontology.py#L233)
- `InlineCheckBesideOpenRouteTests.test_the_anyone_user_type_counts_the_checked_routes` — method, [line 238](../../../../tests/test_ontology.py#L238)
