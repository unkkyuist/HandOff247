---
generator: HandOff247
id: "file:tests/test_analyzers.py"
type: File
source: "tests/test_analyzers.py"
---

# `tests/test_analyzers.py`

> Regression tests for `analyzers/`, `inventory.py` and `connect.py`: when a Blueprint or APIRouter prefix is applied and when the path stays as declared, `add_url_rule` and `MethodView` routes, Markdown summary extractio…

- **Class:** File — A file of the project (images and other assets are left out).
- **Language:** Python
- **Kind of file:** test
- **Lines:** 458
- **Source:** [tests/test_analyzers.py](../../../../tests/test_analyzers.py)

**Notes from the previous owner**

> Regression tests for `analyzers/`, `inventory.py` and `connect.py`: when a Blueprint or APIRouter prefix is applied and when the path stays as declared, `add_url_rule` and `MethodView` routes, Markdown summary extraction, library bundles recognised by their licence banner.

**defines** →

- `AddUrlRule` · [tests/test_analyzers.py:91](../../../../tests/test_analyzers.py#L91)
- `ApiRouterJoin` · [tests/test_analyzers.py:288](../../../../tests/test_analyzers.py#L288)
- `BannerVendored` · [tests/test_analyzers.py:349](../../../../tests/test_analyzers.py#L349)
- `BlueprintPrefix` · [tests/test_analyzers.py:28](../../../../tests/test_analyzers.py#L28)
- `MarkdownSummary` · [tests/test_analyzers.py:317](../../../../tests/test_analyzers.py#L317)
- `PrefixNeedsVisibleRegistration` · [tests/test_analyzers.py:173](../../../../tests/test_analyzers.py#L173)
- `ReboundBlueprintName` · [tests/test_analyzers.py:234](../../../../tests/test_analyzers.py#L234)

**imports** →

- [`handoff247/analyzers/__init__.py`](handoff247__analyzers____init__.py.md) · [tests/test_analyzers.py:12](../../../../tests/test_analyzers.py#L12)
- [`handoff247/model.py`](handoff247__model.py.md) · [tests/test_analyzers.py:14](../../../../tests/test_analyzers.py#L14)
- [`handoff247/pipeline.py`](handoff247__pipeline.py.md) · [tests/test_analyzers.py:178](../../../../tests/test_analyzers.py#L178)

**refers to** →

- [`README.md`](README.md.md) · [tests/test_analyzers.py:319](../../../../tests/test_analyzers.py#L319)

**is part of** ←

- [`tests`](../areas/tests.md)

## Comment in the file

Regression tests for the per-language analysers (synthetic input only). *(module docstring)*

## Defined here

- `BlueprintPrefix` — class, [line 28](../../../../tests/test_analyzers.py#L28)
- `BlueprintPrefix.test_literal_prefix_is_part_of_the_route_path` — method, [line 29](../../../../tests/test_analyzers.py#L29)
- `BlueprintPrefix.test_register_blueprint_literal_overrides` — method, [line 50](../../../../tests/test_analyzers.py#L50)
- `BlueprintPrefix.test_api_router_prefix` — method, [line 60](../../../../tests/test_analyzers.py#L60)
- `BlueprintPrefix.test_non_literal_or_conflicting_prefix_keeps_the_bare_path` — method, [line 70](../../../../tests/test_analyzers.py#L70)
- `BlueprintPrefix.test_plain_app_routes_are_unchanged` — method, [line 86](../../../../tests/test_analyzers.py#L86)
- `AddUrlRule` — class, [line 91](../../../../tests/test_analyzers.py#L91)
- `AddUrlRule.test_function_and_method_view_routes` — method, [line 106](../../../../tests/test_analyzers.py#L106)
- `AddUrlRule.test_methods_and_positional_view_func` — method, [line 110](../../../../tests/test_analyzers.py#L110)
- `AddUrlRule.test_unresolved_rules_yield_no_route` — method, [line 114](../../../../tests/test_analyzers.py#L114)
- `AddUrlRule.test_blueprint_prefix_applies` — method, [line 129](../../../../tests/test_analyzers.py#L129)
- `AddUrlRule.test_method_view_class_methods_attribute_limits_the_verbs` — method, [line 139](../../../../tests/test_analyzers.py#L139)
- `AddUrlRule.test_method_view_non_literal_methods_attribute_yields_no_route` — method, [line 154](../../../../tests/test_analyzers.py#L154)
- `PrefixNeedsVisibleRegistration` — class, [line 173](../../../../tests/test_analyzers.py#L173) — A prefix is stated only when the blueprint or router AND its registration are in the same file.
- `PrefixNeedsVisibleRegistration.test_registration_in_another_file_keeps_the_declared_path` — method, [line 176](../../../../tests/test_analyzers.py#L176)
- `PrefixNeedsVisibleRegistration.test_unregistered_router_and_add_url_rule_keep_the_declared_path` — method, [line 200](../../../../tests/test_analyzers.py#L200)
- `PrefixNeedsVisibleRegistration.test_computed_registration_prefix_discloses_the_constructor_prefix` — method, [line 220](../../../../tests/test_analyzers.py#L220)
- `ReboundBlueprintName` — class, [line 234](../../../../tests/test_analyzers.py#L234) — A name that is bound more than once in the file is not resolved to a prefix.
- `ReboundBlueprintName.test_single_binding_is_resolved` — method, [line 245](../../../../tests/test_analyzers.py#L245)
- `ReboundBlueprintName.test_nested_blueprint_of_the_same_name` — method, [line 248](../../../../tests/test_analyzers.py#L248)
- `ReboundBlueprintName.test_reassigned_after_the_constructor` — method, [line 259](../../../../tests/test_analyzers.py#L259)
- `ReboundBlueprintName.test_function_parameter_of_the_same_name` — method, [line 265](../../../../tests/test_analyzers.py#L265)
- `ReboundBlueprintName.test_prefix_attribute_assigned_after_construction` — method, [line 274](../../../../tests/test_analyzers.py#L274)
- `ApiRouterJoin` — class, [line 288](../../../../tests/test_analyzers.py#L288)
- `ApiRouterJoin.test_empty_path_is_the_prefix_itself` — method, [line 289](../../../../tests/test_analyzers.py#L289)
- `ApiRouterJoin.test_flask_empty_rule_is_the_prefix_itself` — method, [line 306](../../../../tests/test_analyzers.py#L306)
- `MarkdownSummary` — class, [line 317](../../../../tests/test_analyzers.py#L317)
- `MarkdownSummary.test_bracket_flood_is_not_quadratic` — method, [line 323](../../../../tests/test_analyzers.py#L323)
- `MarkdownSummary.test_normal_document_is_unchanged` — method, [line 328](../../../../tests/test_analyzers.py#L328)
- `BannerVendored` — class, [line 349](../../../../tests/test_analyzers.py#L349) — A bundled third-party library outside vendor/ is tagged, listed and kept out of the operations.
- `BannerVendored.test_banner_library_in_static_folder_is_vendored_and_has_no_operations` — method, [line 370](../../../../tests/test_analyzers.py#L370)
- `BannerVendored.test_marker_comments_and_css` — method, [line 387](../../../../tests/test_analyzers.py#L387)
- `BannerVendored.test_project_that_puts_a_banner_on_its_files_is_not_affected` — method, [line 400](../../../../tests/test_analyzers.py#L400)
- `BannerVendored.test_only_file_of_its_language_is_not_tagged` — method, [line 413](../../../../tests/test_analyzers.py#L413)
- `BannerVendored.test_small_banner_file_outside_a_library_folder_is_not_tagged` — method, [line 421](../../../../tests/test_analyzers.py#L421)
- `BannerVendored.test_large_banner_file_outside_a_library_folder_is_tagged` — method, [line 430](../../../../tests/test_analyzers.py#L430)
- `BannerVendored.test_banner_after_the_first_lines_does_not_count` — method, [line 440](../../../../tests/test_analyzers.py#L440)
- `BannerVendored.test_vendor_folder_tables_are_left_out_the_same_way` — method, [line 447](../../../../tests/test_analyzers.py#L447)
