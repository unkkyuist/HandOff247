---
generator: HandOff247
id: "file:tests/test_review_routes.py"
type: File
source: "tests/test_review_routes.py"
---

# `tests/test_review_routes.py`

> Regression tests from the review before 1.0, routes: the same path on two blueprints stays two features with qualified ids and `url_for('blueprint.handler')` reaches the right one; keyword, computed, mixed and aliased r…

- **Class:** File — A file of the project (images and other assets are left out).
- **Language:** Python
- **Kind of file:** test
- **Lines:** 401
- **Source:** [tests/test_review_routes.py](../../../../tests/test_review_routes.py)

**Notes from the previous owner**

> Regression tests from the review before 1.0, routes: the same path on two blueprints stays two features with qualified ids and `url_for('blueprint.handler')` reaches the right one; keyword, computed, mixed and aliased registrations; annotated and imported blueprints.

**defines** →

- `AnnotatedAndImportedTests` · [tests/test_review_routes.py:375](../../../../tests/test_review_routes.py#L375)
- `ProjectCase` · [tests/test_review_routes.py:32](../../../../tests/test_review_routes.py#L32)
- `RegistrationFormsTests` · [tests/test_review_routes.py:300](../../../../tests/test_review_routes.py#L300)
- `SamePathOnTwoBlueprintsOfOneFileTests` · [tests/test_review_routes.py:204](../../../../tests/test_review_routes.py#L204)
- `SamePathOnTwoBlueprintsTests` · [tests/test_review_routes.py:117](../../../../tests/test_review_routes.py#L117)

**imports** →

- [`handoff247/pipeline.py`](handoff247__pipeline.py.md) · [tests/test_review_routes.py:16](../../../../tests/test_review_routes.py#L16)

**is part of** ←

- [`tests`](../areas/tests.md)

## Comment in the file

Routes on Flask blueprints and FastAPI routers: distinct features, endpoint lookup, URL prefixes. *(module docstring)*

## Defined here

- `analyse` — function, [line 19](../../../../tests/test_review_routes.py#L19) — The analysed project for a small synthetic tree; the caller removes ``.tmp_dir``.
- `ProjectCase` — class, [line 32](../../../../tests/test_review_routes.py#L32)
- `ProjectCase.setUpClass` — method, [line 36](../../../../tests/test_review_routes.py#L36)
- `ProjectCase.tearDownClass` — method, [line 43](../../../../tests/test_review_routes.py#L43)
- `ProjectCase.prefix_gaps` — method, [line 46](../../../../tests/test_review_routes.py#L46)
- `ProjectCase.term` — method, [line 49](../../../../tests/test_review_routes.py#L49)
- `SamePathOnTwoBlueprintsTests` — class, [line 117](../../../../tests/test_review_routes.py#L117)
- `SamePathOnTwoBlueprintsTests.test_every_route_is_a_feature_of_its_own` — method, [line 121](../../../../tests/test_review_routes.py#L121)
- `SamePathOnTwoBlueprintsTests.test_the_path_is_kept_as_declared` — method, [line 128](../../../../tests/test_review_routes.py#L128)
- `SamePathOnTwoBlueprintsTests.test_each_feature_describes_its_own_handler` — method, [line 134](../../../../tests/test_review_routes.py#L134)
- `SamePathOnTwoBlueprintsTests.test_each_route_of_the_project_carries_the_id_of_its_feature` — method, [line 143](../../../../tests/test_review_routes.py#L143)
- `SamePathOnTwoBlueprintsTests.test_an_id_that_is_unique_is_not_qualified` — method, [line 149](../../../../tests/test_review_routes.py#L149)
- `SamePathOnTwoBlueprintsTests.test_a_blueprint_endpoint_leads_to_the_route_of_that_blueprint` — method, [line 152](../../../../tests/test_review_routes.py#L152)
- `SamePathOnTwoBlueprintsTests.test_a_bare_handler_name_that_fits_two_functions_leads_nowhere` — method, [line 157](../../../../tests/test_review_routes.py#L157)
- `SamePathOnTwoBlueprintsTests.test_redirects_resolve_the_same_way` — method, [line 162](../../../../tests/test_review_routes.py#L162)
- `SamePathOnTwoBlueprintsTests.test_screens_are_shown_by_their_own_routes` — method, [line 169](../../../../tests/test_review_routes.py#L169)
- `SamePathOnTwoBlueprintsTests.test_every_reference_names_an_existing_feature` — method, [line 174](../../../../tests/test_review_routes.py#L174)
- `SamePathOnTwoBlueprintsOfOneFileTests` — class, [line 204](../../../../tests/test_review_routes.py#L204)
- `SamePathOnTwoBlueprintsOfOneFileTests.test_the_blueprint_tells_them_apart` — method, [line 207](../../../../tests/test_review_routes.py#L207)
- `RegistrationFormsTests` — class, [line 300](../../../../tests/test_review_routes.py#L300)
- `RegistrationFormsTests.test_a_keyword_registration_is_read_like_a_positional_one` — method, [line 305](../../../../tests/test_review_routes.py#L305)
- `RegistrationFormsTests.test_a_computed_prefix_keeps_the_declared_path_and_says_so` — method, [line 310](../../../../tests/test_review_routes.py#L310)
- `RegistrationFormsTests.test_two_registrations_with_different_prefixes_state_neither` — method, [line 319](../../../../tests/test_review_routes.py#L319)
- `AnnotatedAndImportedTests` — class, [line 375](../../../../tests/test_review_routes.py#L375)
- `AnnotatedAndImportedTests.test_an_annotated_assignment_is_a_blueprint_too` — method, [line 379](../../../../tests/test_review_routes.py#L379)
- `AnnotatedAndImportedTests.test_routes_on_an_imported_name_are_disclosed_once_for_the_file` — method, [line 387](../../../../tests/test_review_routes.py#L387)
- `AnnotatedAndImportedTests.test_a_route_on_an_application_made_in_the_file_is_not_a_gap` — method, [line 396](../../../../tests/test_review_routes.py#L396)
