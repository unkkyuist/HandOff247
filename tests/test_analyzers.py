"""Regression tests for the per-language analysers (synthetic input only)."""
from __future__ import annotations

import sys
import tempfile
import time
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from handoff247.analyzers import docs as docs_an  # noqa: E402
from handoff247.analyzers import python as py_an  # noqa: E402
from handoff247.model import Fact, FileInfo  # noqa: E402


def _py(text: str) -> list[Fact]:
    f = FileInfo("app.py", "python", "code", text=text)
    facts: list[Fact] = []
    py_an.analyze(f, facts)
    return facts


def _routes(text: str) -> list[tuple[str, str, str, int]]:
    return sorted((x.data["verb"], x.data["path"], x.data["handler"], x.line) for x in _py(text) if x.kind == "route")


class BlueprintPrefix(unittest.TestCase):
    def test_literal_prefix_is_part_of_the_route_path(self):
        src = (
            "from flask import Blueprint\n"
            "staff = Blueprint('staff', __name__, url_prefix='/staff')\n"
            "pub = Blueprint('pub', __name__)\n"
            "@pub.route('/list')\n"
            "def index():\n"
            "    return 'a'\n"
            "@staff.route('/list')\n"
            "def index():\n"
            "    return 'b'\n"
            "app.register_blueprint(staff)\n"
            "app.register_blueprint(pub)\n"
        )
        self.assertEqual([(v, p) for v, p, _h, _l in _routes(src)], [("GET", "/list"), ("GET", "/staff/list")])
        by_path = {x.data["path"]: x.data for x in _py(src) if x.kind == "route"}
        self.assertEqual(by_path["/staff/list"].get("blueprint"), "staff")
        self.assertEqual(by_path["/staff/list"]["handler"], "index")
        self.assertNotIn("declared_prefix", by_path["/staff/list"])
        self.assertNotIn("declared_prefix", by_path["/list"])

    def test_register_blueprint_literal_overrides(self):
        src = (
            "admin = Blueprint('admin', __name__, url_prefix='/a')\n"
            "@admin.route('orders', methods=['GET', 'POST'])\n"
            "def orders():\n"
            "    return ''\n"
            "app.register_blueprint(admin, url_prefix='/admin/')\n"
        )
        self.assertEqual([(v, p) for v, p, _h, _l in _routes(src)], [("GET,POST", "/admin/orders")])

    def test_api_router_prefix(self):
        src = (
            "router = APIRouter(prefix='/v1')\n"
            "@router.get('/items')\n"
            "def items():\n"
            "    return []\n"
            "app.include_router(router)\n"
        )
        self.assertEqual([(v, p) for v, p, _h, _l in _routes(src)], [("GET", "/v1/items")])

    def test_non_literal_or_conflicting_prefix_keeps_the_bare_path(self):
        src = (
            "PREFIX = '/x'\n"
            "bp = Blueprint('bp', __name__, url_prefix=PREFIX)\n"
            "two = Blueprint('two', __name__, url_prefix='/one')\n"
            "@bp.route('/list')\n"
            "def a():\n"
            "    return ''\n"
            "@two.route('/list2')\n"
            "def b():\n"
            "    return ''\n"
            "app.register_blueprint(two, url_prefix='/1')\n"
            "other.register_blueprint(two, url_prefix='/2')\n"
        )
        self.assertEqual([(v, p) for v, p, _h, _l in _routes(src)], [("GET", "/list"), ("GET", "/list2")])

    def test_plain_app_routes_are_unchanged(self):
        src = "@app.route('/')\ndef home():\n    return ''\n"
        self.assertEqual(_routes(src), [("GET", "/", "home", 2)])


class AddUrlRule(unittest.TestCase):
    SRC = (
        "def report():\n"
        "    return render_template('report.html')\n"
        "class ItemView(MethodView):\n"
        "    def get(self):\n"
        "        return render_template('items.html')\n"
        "    def post(self):\n"
        "        db.execute('INSERT INTO items (name) VALUES (?)')\n"
        "    def helper(self):\n"
        "        return 1\n"
        "app.add_url_rule('/report', view_func=report)\n"
        "app.add_url_rule('/items', view_func=ItemView.as_view('items'))\n"
    )

    def test_function_and_method_view_routes(self):
        self.assertEqual(_routes(self.SRC), [("GET", "/items", "get", 4), ("GET", "/report", "report", 1),
                                             ("POST", "/items", "post", 6)])

    def test_methods_and_positional_view_func(self):
        src = "def save():\n    return ''\napp.add_url_rule('/save', 'save', save, methods=['POST'])\n"
        self.assertEqual(_routes(src), [("POST", "/save", "save", 1)])

    def test_unresolved_rules_yield_no_route(self):
        src = (
            "RULE = '/r'\n"
            "def report():\n"
            "    return ''\n"
            "app.add_url_rule(RULE, view_func=report)\n"
            "app.add_url_rule('/l', view_func=lambda: '')\n"
            "app.add_url_rule('/i', view_func=imported_view)\n"
            "app.add_url_rule('/m', view_func=report, methods=METHODS)\n"
            "class Base(MethodView):\n"
            "    pass\n"
            "app.add_url_rule('/b', view_func=Base.as_view('b'))\n"
        )
        self.assertEqual(_routes(src), [])

    def test_blueprint_prefix_applies(self):
        src = (
            "bp = Blueprint('bp', __name__, url_prefix='/adm')\n"
            "def report():\n"
            "    return ''\n"
            "bp.add_url_rule('/report', view_func=report)\n"
            "app.register_blueprint(bp)\n"
        )
        self.assertEqual(_routes(src), [("GET", "/adm/report", "report", 2)])

    def test_method_view_class_methods_attribute_limits_the_verbs(self):
        src = (
            "class V(MethodView):\n"
            "    methods = ['GET']\n"
            "    def get(self):\n"
            "        return ''\n"
            "    def post(self):\n"
            "        return ''\n"
            "app.add_url_rule('/v', view_func=V.as_view('v'))\n"
        )
        self.assertEqual(_routes(src), [("GET", "/v", "get", 3)])
        # the methods keyword of add_url_rule still wins over the class attribute
        both = src.replace("V.as_view('v'))", "V.as_view('v'), methods=('GET', 'POST'))")
        self.assertEqual(_routes(both), [("GET", "/v", "get", 3), ("POST", "/v", "post", 5)])

    def test_method_view_non_literal_methods_attribute_yields_no_route(self):
        src = (
            "class V(MethodView):\n"
            "    methods = ALLOWED\n"
            "    def get(self):\n"
            "        return ''\n"
            "    def post(self):\n"
            "        return ''\n"
            "app.add_url_rule('/v', view_func=V.as_view('v'))\n"
        )
        self.assertEqual(_routes(src), [])
        mixed = src.replace("ALLOWED", "['GET', OTHER]")
        self.assertEqual(_routes(mixed), [])


def _route_data(text: str) -> list[dict]:
    return sorted((x.data for x in _py(text) if x.kind == "route"), key=lambda d: (d["path"], d["verb"]))


class PrefixNeedsVisibleRegistration(unittest.TestCase):
    """A prefix is stated only when the blueprint or router AND its registration are in the same file."""

    def test_registration_in_another_file_keeps_the_declared_path(self):
        # through the real pipeline: the real URL is /api/v2/x, so /a/x must not be stated
        from handoff247.pipeline import analyze_project
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "proj"
            root.mkdir()
            (root / "views.py").write_text(
                "from flask import Blueprint\n"
                "bp = Blueprint('a', __name__, url_prefix='/a')\n"
                "@bp.route('/x')\n"
                "def x():\n"
                "    return ''\n", encoding="utf-8")
            (root / "app.py").write_text(
                "from flask import Flask\n"
                "from views import bp\n"
                "app = Flask(__name__)\n"
                "app.register_blueprint(bp, url_prefix='/api/v2')\n", encoding="utf-8")
            project = analyze_project(root)
        routes = [x.data for x in project.facts if x.kind == "route"]
        self.assertEqual(len(routes), 1)
        self.assertEqual(routes[0]["path"], "/x")
        self.assertEqual(routes[0]["blueprint"], "bp")
        self.assertEqual(routes[0]["declared_prefix"], "/a")

    def test_unregistered_router_and_add_url_rule_keep_the_declared_path(self):
        src = (
            "router = APIRouter(prefix='/v1')\n"
            "plain = APIRouter()\n"
            "bp = Blueprint('bp', __name__, url_prefix='/adm')\n"
            "@router.get('/items')\n"
            "def items():\n"
            "    return []\n"
            "@plain.get('/p')\n"
            "def p():\n"
            "    return []\n"
            "def report():\n"
            "    return ''\n"
            "bp.add_url_rule('/report', view_func=report)\n"
        )
        data = _route_data(src)
        self.assertEqual([(d["path"], d.get("blueprint"), d.get("declared_prefix")) for d in data],
                         [("/items", "router", "/v1"), ("/p", "plain", None), ("/report", "bp", "/adm")])
        self.assertNotIn("declared_prefix", data[1])

    def test_computed_registration_prefix_discloses_the_constructor_prefix(self):
        src = (
            "bp = Blueprint('bp', __name__, url_prefix='/a')\n"
            "@bp.route('/x')\n"
            "def x():\n"
            "    return ''\n"
            "app.register_blueprint(bp, url_prefix=PREFIX)\n"
        )
        self.assertEqual([(d["path"], d.get("declared_prefix")) for d in _route_data(src)], [("/x", "/a")])
        for registration in ("app.register_blueprint(bp, **options)\n", "app.include_router(bp)\n"):
            other = src.replace("app.register_blueprint(bp, url_prefix=PREFIX)\n", registration)
            self.assertEqual([d["path"] for d in _route_data(other)], ["/x"], registration)


class ReboundBlueprintName(unittest.TestCase):
    """A name that is bound more than once in the file is not resolved to a prefix."""

    HEAD = "bp = Blueprint('a', __name__, url_prefix='/a')\n"
    TAIL = "app.register_blueprint(bp)\n"

    def _paths(self, body: str) -> list[str]:
        data = _route_data(self.HEAD + body + self.TAIL)
        self.assertTrue(all("declared_prefix" not in d for d in data), data)
        return [d["path"] for d in data]

    def test_single_binding_is_resolved(self):
        self.assertEqual(self._paths("@bp.route('/x')\ndef x():\n    return ''\n"), ["/a/x"])

    def test_nested_blueprint_of_the_same_name(self):
        body = (
            "def make():\n"
            "    bp = Blueprint('b', __name__, url_prefix='/b')\n"
            "    @bp.route('/x')\n"
            "    def x():\n"
            "        return ''\n"
            "    return bp\n"
        )
        self.assertEqual(self._paths(body), ["/x"])

    def test_reassigned_after_the_constructor(self):
        route = "@bp.route('/x')\ndef x():\n    return ''\n"
        for rebind in ("bp = make_other()\n", "bp: Blueprint = make_other()\n", "bp += other\n",
                       "bp, other = pair()\n", "for bp in many:\n    pass\n", "from elsewhere import bp\n"):
            self.assertEqual(self._paths(rebind + route), ["/x"], rebind)

    def test_function_parameter_of_the_same_name(self):
        body = (
            "def register(bp):\n"
            "    @bp.route('/x')\n"
            "    def x():\n"
            "        return ''\n"
        )
        self.assertEqual(self._paths(body), ["/x"])

    def test_prefix_attribute_assigned_after_construction(self):
        route = "@bp.route('/x')\ndef x():\n    return ''\n"
        self.assertEqual(self._paths("bp.url_prefix = P\n" + route), ["/x"])
        src = (
            "router = APIRouter(prefix='/r')\n"
            "router.prefix = P\n"
            "@router.get('/x')\n"
            "def x():\n"
            "    return ''\n"
            "app.include_router(router)\n"
        )
        self.assertEqual([(d["path"], d.get("declared_prefix")) for d in _route_data(src)], [("/x", None)])


class ApiRouterJoin(unittest.TestCase):
    def test_empty_path_is_the_prefix_itself(self):
        src = (
            "router = APIRouter(prefix='/items')\n"
            "@router.get('')\n"
            "def listing():\n"
            "    return []\n"
            "@router.get('/')\n"
            "def slash():\n"
            "    return []\n"
            "@router.get('/{item_id}')\n"
            "def one(item_id):\n"
            "    return {}\n"
            "app.include_router(router, prefix='/api')\n"
        )
        self.assertEqual([(d["path"], d["handler"]) for d in _route_data(src)],
                         [("/api/items", "listing"), ("/api/items/", "slash"), ("/api/items/{item_id}", "one")])

    def test_flask_empty_rule_is_the_prefix_itself(self):
        src = (
            "bp = Blueprint('bp', __name__, url_prefix='/adm')\n"
            "@bp.route('')\n"
            "def root():\n"
            "    return ''\n"
            "app.register_blueprint(bp)\n"
        )
        self.assertEqual([d["path"] for d in _route_data(src)], ["/adm"])


class MarkdownSummary(unittest.TestCase):
    def _md(self, text: str) -> FileInfo:
        f = FileInfo("README.md", "markdown", "docs", text=text)
        docs_an.analyze_markdown(f, [])
        return f

    def test_bracket_flood_is_not_quadratic(self):
        t0 = time.perf_counter()
        self._md("[" * 100000 + "](" * 1000)
        self.assertLess(time.perf_counter() - t0, 2.0)

    def test_normal_document_is_unchanged(self):
        f = self._md("# Title\n\nSee the [guide](docs/guide.md) and *run* it. More text.\n\n[site](https://a.test/x)\n")
        self.assertEqual(f.summary, "See the guide and run it.")
        self.assertEqual(f.imports, [("docs/guide.md", 3)])


_SWITCH = (
    "function run(op) {\n"
    "  switch (op) {\n"
    "    case '%s.open': return 1;\n"
    "    case '%s.close': return 2;\n"
    "    case '%s.reset': return 3;\n"
    "  }\n"
    "}\n"
)


def _switch(prefix: str) -> str:
    return _SWITCH % (prefix, prefix, prefix)


class BannerVendored(unittest.TestCase):
    """A bundled third-party library outside vendor/ is tagged, listed and kept out of the operations."""

    def _project(self, sources: dict[str, str]):
        from handoff247.pipeline import analyze_project
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "proj"
            for rel, text in sources.items():
                full = root / rel
                full.parent.mkdir(parents=True, exist_ok=True)
                full.write_text(text, encoding="utf-8")
            return analyze_project(root)

    @staticmethod
    def _tags(project, path: str) -> list[str]:
        return next(f.tags for f in project.files if f.path == path)

    @staticmethod
    def _table_files(project) -> list[str]:
        return sorted({t["file"] for t in project.links["tables"]})

    def test_banner_library_in_static_folder_is_vendored_and_has_no_operations(self):
        p = self._project({
            "static/widgetlib.js": "/*! WidgetLib v1.2.3 | MIT licence */\n" + _switch("widget"),
            "static/app.js": _switch("app"),
            "src/main.js": "function main() { return 1; }\n",
        })
        tags = self._tags(p, "static/widgetlib.js")
        self.assertIn("vendored", tags)
        self.assertTrue(any("inferred" in x and "banner" in x for x in tags), tags)
        self.assertNotIn("vendored", self._tags(p, "static/app.js"))
        self.assertNotIn("vendored", self._tags(p, "src/main.js"))
        self.assertEqual(self._table_files(p), ["static/app.js"])
        keys = [op["key"] for t in p.links["tables"] for op in t["ops"]]
        self.assertEqual(keys, ["app.open", "app.close", "app.reset"])
        # not hidden: the file stays in the inventory and the left-out table is reported
        self.assertEqual(p.links["vendored_tables"], [{"file": "static/widgetlib.js", "tables": 1}])

    def test_marker_comments_and_css(self):
        p = self._project({
            "public/gridlib.mjs": "/**\n * GridLib\n * @license MIT\n */\n" + _switch("grid"),
            "public/page.mjs": _switch("page"),
            "public/extra.js": "// plain\nfunction extra() { return 2; }\n",
            "assets/framework.css": "/*! Framework v2.0 */\nbody { margin: 0; }\n",
            "assets/site.css": "body { color: black; }\n",
        })
        self.assertIn("vendored", self._tags(p, "public/gridlib.mjs"))
        self.assertIn("vendored", self._tags(p, "assets/framework.css"))
        self.assertNotIn("vendored", self._tags(p, "assets/site.css"))
        self.assertEqual(self._table_files(p), ["public/page.mjs"])

    def test_project_that_puts_a_banner_on_its_files_is_not_affected(self):
        head = "// SPDX-License-Identifier: MIT\n"
        p = self._project({
            "lib/alpha.js": head + _switch("alpha"),
            "lib/beta.js": head + _switch("beta"),
            "lib/gamma.js": head + "function gamma() { return 3; }\n",
            "lib/delta.js": "function delta() { return 4; }\n",
        })
        for path in ("lib/alpha.js", "lib/beta.js", "lib/gamma.js", "lib/delta.js"):
            self.assertNotIn("vendored", self._tags(p, path), path)
        self.assertEqual(self._table_files(p), ["lib/alpha.js", "lib/beta.js"])
        self.assertEqual(p.links["vendored_tables"], [])

    def test_only_file_of_its_language_is_not_tagged(self):
        p = self._project({
            "static/only.js": "/*! Only v1 */\n" + _switch("only"),
            "app.py": "print('x')\n",
        })
        self.assertNotIn("vendored", self._tags(p, "static/only.js"))
        self.assertEqual(self._table_files(p), ["static/only.js"])

    def test_small_banner_file_outside_a_library_folder_is_not_tagged(self):
        p = self._project({
            "src/core.js": "/** @license MIT */\n" + _switch("core"),
            "src/other.js": "function other() { return 1; }\n",
            "src/more.js": "function more() { return 2; }\n",
        })
        self.assertNotIn("vendored", self._tags(p, "src/core.js"))
        self.assertEqual(self._table_files(p), ["src/core.js"])

    def test_large_banner_file_outside_a_library_folder_is_tagged(self):
        filler = "".join("var filler%d = %d;\n" % (i, i) for i in range(9000))
        p = self._project({
            "js/biglib.js": "/*! BigLib v4 */\n" + _switch("big") + filler,
            "js/app.js": _switch("app"),
            "js/util.js": "function util() { return 1; }\n",
        })
        self.assertIn("vendored", self._tags(p, "js/biglib.js"))
        self.assertEqual(self._table_files(p), ["js/app.js"])

    def test_banner_after_the_first_lines_does_not_count(self):
        p = self._project({
            "static/late.js": "\n" * 8 + "/*! not a header */\n" + _switch("late"),
            "static/app.js": "function app() { return 1; }\n",
        })
        self.assertNotIn("vendored", self._tags(p, "static/late.js"))

    def test_vendor_folder_tables_are_left_out_the_same_way(self):
        p = self._project({
            "vendor/thing.js": _switch("thing"),
            "src/app.js": _switch("app"),
        })
        self.assertEqual(self._tags(p, "vendor/thing.js"), ["vendored"])
        self.assertEqual(self._table_files(p), ["src/app.js"])
        self.assertEqual(p.links["vendored_tables"], [{"file": "vendor/thing.js", "tables": 1}])


if __name__ == "__main__":
    unittest.main()
