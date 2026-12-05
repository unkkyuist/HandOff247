"""Regression tests for two reviewed defects of the user-context pages.

1. A gap the model records for one route (its URL may start with a prefix that was not applied)
   reaches every place that describes that route: USERS.md, also for a project without screens,
   the feature card, the wiki feature page and ``trace --feature``.
2. Text read from the project is shown as the characters it is: an ``&`` in it is always escaped,
   once, also when it looks like an entity.

Run: python -m unittest discover -s tests
"""
from __future__ import annotations

import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from handoff247 import notes as notes_mod  # noqa: E402
from handoff247.build import write_pack  # noqa: E402
from handoff247.explore import Explorer, format_feature  # noqa: E402
from handoff247.journeys import empty  # noqa: E402
from handoff247.pipeline import analyze_project  # noqa: E402
from handoff247.render_users import cell, code, neutral, plain  # noqa: E402

BLUEPRINT_ONLY = '''from flask import Flask, Blueprint, session, abort, jsonify
api = Blueprint("api", __name__, url_prefix="/api")

@api.route("/orders")
def orders():
    if session.get("role") != "admin" and not session.get("sudo"):
        abort(403)
    return jsonify([])

@api.route("/health")
def health():
    return "ok"
'''

ROUTERS = '''from fastapi import FastAPI, APIRouter
app = FastAPI()
api = APIRouter(prefix="/api")
users = APIRouter(prefix="/users")
api.include_router(users)
app.include_router(api, prefix="/v1")
@users.get("/me")
def me(): return {}
@api.get("/ping")
def ping(): return {}
'''

ENTITY_APP = '''from flask import Flask, render_template, flash
app = Flask(__name__)
@app.route("/p")
def p():
    flash("Use <b>bold</b> & `ticks` | pipes &amp; done")
    return render_template("p.html")
'''

ENTITY_PAGE = '''<html><head><title>A &amp;lt;b&amp;gt; &#60;i&#62;</title></head><body>
<h1>Heading</h1>
</body></html>
'''


def build(tmp: Path, name: str, files: dict[str, str]):
    """Analyse a small project written into ``tmp`` and write its pack; returns (project, pages by path)."""
    root = tmp / name
    for rel, text in files.items():
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    project = analyze_project(root, name)
    out = tmp / (name + "-pack")
    write_pack(project, out, notes_mod.load(None), "local", "", "2026-01-01")
    pages = {p.relative_to(out).as_posix(): p.read_text(encoding="utf-8")
             for p in out.rglob("*") if p.suffix in (".md", ".txt")}
    return project, pages


def outside_code(text: str) -> str:
    """The text of a Markdown page without its fenced blocks and code spans."""
    text = re.sub(r"(?ms)^```.*?^```", "", text)
    return re.sub(r"(?<!`)(`+)(?!`)(.+?)(?<!`)\1(?!`)", "", text)


class RoutesWithoutScreensTest(unittest.TestCase):
    """A project with analysed routes and no template still gets its features and gaps in USERS.md."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp())
        cls.project, cls.pages = build(cls.tmp, "blueprint", {"api.py": BLUEPRINT_ONLY})
        cls.users = cls.pages["USERS.md"]

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def test_the_model_has_what_the_test_is_about(self):
        j = self.project.links["journeys"]
        self.assertEqual(sorted(f["id"] for f in j["features"]), ["GET /health", "GET /orders"])
        self.assertEqual(j["screens"], [])
        self.assertTrue([g for g in j["gaps"] if "url_prefix '/api'" in g["what"]], j["gaps"])

    def test_the_page_does_not_claim_that_no_route_was_found(self):
        self.assertNotIn("No screens, role checks or routes with handlers were found", self.users)

    def test_the_features_are_listed(self):
        self.assertIn("`GET /orders`", self.users)
        self.assertIn("`GET /health`", self.users)

    def test_the_prefix_gap_is_on_the_page(self):
        self.assertIn("declared on blueprint api", self.users)
        self.assertIn("url_prefix '/api'", self.users)

    def test_no_user_type_is_made_up(self):
        self.assertEqual(self.project.links["journeys"]["user_types"], [])
        self.assertIn("No user type was derived", self.users)

    def test_the_wiki_feature_page_carries_the_gap(self):
        page = self.pages["wiki/features/GET-__health.md"]
        self.assertIn("url_prefix '/api'", page)


class NothingFoundTest(unittest.TestCase):
    """The sentence about nothing being found is kept for a project that really has nothing."""

    def test_a_library_still_gets_the_plain_statement(self):
        tmp = Path(tempfile.mkdtemp())
        try:
            _, pages = build(tmp, "lib", {"lib.py": "def add(a, b):\n    return a + b\n"})
            self.assertIn("there is nothing to show from a user's side", pages["USERS.md"])
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


class FeatureGapTest(unittest.TestCase):
    """The feature card, the wiki page and ``trace --feature`` say that the URL may start with a prefix."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp())
        cls.project, cls.pages = build(cls.tmp, "routers", {"p5.py": ROUTERS})
        cls.ex = Explorer(cls.project)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def test_the_card_lists_the_gap_under_not_verified(self):
        card = self.ex.feature("GET /me")
        hits = [x for x in card["not_verified"] if "declared on router users" in x]
        self.assertEqual(len(hits), 1, card["not_verified"])
        self.assertIn("prefix '/users'", hits[0])
        self.assertIn("p5.py:", hits[0])

    def test_trace_feature_prints_it(self):
        text = format_feature(self.ex.feature("GET /me"))
        self.assertIn("the real URL may start with a prefix", text.split("not verified by the analysis:")[1])

    def test_the_wiki_feature_page_shows_it(self):
        page = self.pages["wiki/features/GET-__me.md"]
        self.assertIn("the real URL may start with a prefix", page.split("## Not verified by the analysis")[1])

    def test_a_route_whose_prefix_was_applied_does_not_get_it(self):
        card = self.ex.feature("GET /v1/api/ping")
        self.assertFalse([x for x in card["not_verified"] if "prefix" in x], card["not_verified"])
        self.assertNotIn("may start with a prefix", self.pages["wiki/features/GET-__v1__api__ping.md"])


def _explorer(features: list[dict], gaps: list[dict]) -> Explorer:
    j = empty()
    j["features"] = features
    j["gaps"] = gaps
    return Explorer(SimpleNamespace(links={"journeys": j}))


def _feat(fid: str, file: str, line: int, analysed: bool = True) -> dict:
    return {"id": fid, "file": file, "line": line, "analysed": analysed}


class GapMatchTest(unittest.TestCase):
    """A gap is tied to a feature by the place of its route, never by a text that another feature shares."""

    TEXT = "declared on blueprint bp; where it is registered was not found in this file"

    def test_colliding_routes_are_told_apart_by_file(self):
        ex = _explorer([_feat("GET /list (admin.py)", "admin.py", 3), _feat("GET /list (shop.py)", "shop.py", 3)],
                       [{"what": f"GET /list: {self.TEXT}", "file": "admin.py", "line": 3}])
        self.assertEqual(len(ex.feature_gaps("GET /list (admin.py)")), 1)
        self.assertEqual(ex.feature_gaps("GET /list (shop.py)"), [])

    def test_the_same_text_at_another_line_is_not_taken(self):
        ex = _explorer([_feat("GET /a", "app.py", 3), _feat("GET /a/b", "app.py", 9)],
                       [{"what": f"GET /a/b: {self.TEXT}", "file": "app.py", "line": 9},
                        {"what": "GET /a: SQL built at run time (q)", "file": "app.py", "line": 5}])
        self.assertEqual(ex.feature_gaps("GET /a"), [])
        self.assertEqual([g["line"] for g in ex.feature_gaps("GET /a/b")], [9])

    def test_two_routes_on_one_line_each_keep_their_own(self):
        ex = _explorer([_feat("GET /x", "app.py", 3), _feat("GET /x: y", "app.py", 3)],
                       [{"what": f"GET /x: {self.TEXT}", "file": "app.py", "line": 3},
                        {"what": f"GET /x: y: {self.TEXT}", "file": "app.py", "line": 3}])
        self.assertEqual([g["what"] for g in ex.feature_gaps("GET /x")], [f"GET /x: {self.TEXT}"])
        self.assertEqual([g["what"] for g in ex.feature_gaps("GET /x: y")], [f"GET /x: y: {self.TEXT}"])

    def test_a_gap_without_a_place_belongs_to_no_feature(self):
        ex = _explorer([_feat("GET /a", "", 0)], [{"what": "GET /a: something", "file": "", "line": 0}])
        self.assertEqual(ex.feature_gaps("GET /a"), [])

    def test_what_the_card_says_itself_is_not_repeated(self):
        ex = _explorer([_feat("GET /a", "srv.js", 3, analysed=False)],
                       [{"what": "GET /a: the handler was not analysed (only Python handlers are followed)",
                         "file": "srv.js", "line": 3}])
        self.assertEqual(ex.feature_gaps("GET /a"), [])


class EscapeHelpersTest(unittest.TestCase):
    """Project text is escaped once, where it enters a line."""

    def test_plain_escapes_every_ampersand(self):
        self.assertEqual(plain("A &lt;b&gt; <i> &amp; &#60; &copy;"), "A &amp;lt;b&amp;gt; &lt;i> &amp;amp; &amp;#60; &amp;copy;")

    def test_neutral_escapes_entity_like_text_outside_code_spans(self):
        self.assertEqual(neutral('shows the message "pipes &amp; done"'), 'shows the message "pipes &amp;amp; done"')
        self.assertEqual(neutral("A &lt;b&gt; <i>"), "A &amp;lt;b&amp;gt; &lt;i>")
        self.assertEqual(neutral("a &copy; `x &amp; <y>` <br> b"), "a &amp;copy; `x &amp; <y>` &lt;br> b")

    def test_a_cell_does_not_escape_its_parts_again(self):
        row = plain("pipes &amp; done") + "<br>" + code("a & <b>") + "<br>" + plain("1 < 2")
        self.assertEqual(cell(row), "pipes &amp;amp; done<br>`a & <b>`<br>1 &lt; 2")

    def test_a_cell_still_stops_markup_a_part_let_through(self):
        self.assertEqual(cell("a <b> & c | d"), "a &lt;b> &amp; c \\| d")


class EntityTextTest(unittest.TestCase):
    """A title and a message that hold entity-like text read as those characters on every page."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp())
        cls.project, cls.pages = build(cls.tmp, "entities", {"app.py": ENTITY_APP, "templates/p.html": ENTITY_PAGE})

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def test_the_model_keeps_what_the_browser_shows(self):
        j = self.project.links["journeys"]
        self.assertEqual(j["screens"][0]["title"], "A &lt;b&gt; <i>")

    def test_the_screen_page_shows_the_title_as_its_characters(self):
        page = self.pages["wiki/screens/templates__p.html.md"]
        self.assertIn("> A &amp;lt;b&amp;gt; &lt;i>", page)

    def test_the_index_shows_the_title_as_its_characters(self):
        self.assertIn("— A &amp;lt;b&amp;gt; &lt;i>", self.pages["wiki/index.md"])

    def test_the_feature_page_shows_the_message_as_its_characters(self):
        page = self.pages["wiki/features/GET-__p.md"]
        self.assertIn('shows the message "Use &lt;b>bold&lt;/b> &amp; `ticks` | pipes &amp;amp; done"', page)

    def test_no_user_context_page_leaves_the_entities_to_the_browser(self):
        for name, text in self.pages.items():
            if not (name == "USERS.md" or name.startswith("wiki/") or name == "llms-full.txt"):
                continue
            text = re.sub(r"(?ms)^```mermaid.*?^```", "", text)      # the diagram has its own escaping (mermaid.py)
            shown = outside_code(text)
            for raw in ("&lt;b&gt;", "pipes &amp; done", "<i>", "<b>"):
                self.assertFalse(raw in shown.replace("&amp;lt;b&amp;gt;", ""), f"{raw} in {name}")

    def test_the_users_page_escapes_once(self):
        users = self.pages["USERS.md"]
        self.assertIn('"A &amp;lt;b&amp;gt; &lt;i>"', users)
        self.assertIn("pipes &amp;amp; done", users)
        self.assertNotIn("&amp;amp;lt;", users)
        self.assertNotIn("&amp;amp;amp;", users)


if __name__ == "__main__":
    unittest.main()
