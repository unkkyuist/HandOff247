"""Regression tests for the journeys model. Run: python -m unittest discover -s tests"""
from __future__ import annotations

import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from handoff247.pipeline import analyze_project  # noqa: E402

APP = '''from flask import Flask, render_template

app = Flask(__name__)


@app.route("/a-b")
def a_dash_b():
    return render_template("my page.v2.html")


@app.route("/gone")
def gone():
    return render_template("nope.html")


@app.route("/twice")
def twice():
    return render_template("other.html")
'''


class TemplateLetterCaseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp())
        root = cls.tmp / "app"
        (root / "templates" / "one").mkdir(parents=True)
        (root / "templates" / "two").mkdir(parents=True)
        (root / "app.py").write_text(APP, encoding="utf-8")
        (root / "templates" / "My Page.v2.html").write_text("<h1>Mine</h1>\n", encoding="utf-8")
        (root / "templates" / "one" / "Other.html").write_text("<h1>One</h1>\n", encoding="utf-8")
        (root / "templates" / "two" / "OTHER.html").write_text("<h1>Two</h1>\n", encoding="utf-8")
        (root / "templates" / "child.html").write_text('{% extends "LAYOUT.html" %}\n<p>x</p>\n', encoding="utf-8")
        (root / "templates" / "layout.html").write_text("<html>{% block body %}{% endblock %}</html>\n", encoding="utf-8")
        cls.j = analyze_project(root, "CaseApp").links["journeys"]

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def gaps_for(self, start: str) -> list[str]:
        return [g["what"] for g in self.j["gaps"] if g["what"].startswith(start)]

    def test_a_name_differing_only_in_letter_case_is_named_and_stays_a_gap(self):
        gaps = self.gaps_for("GET /a-b ")
        self.assertEqual(len(gaps), 1, gaps)
        self.assertIn("templates/My Page.v2.html", gaps[0])
        self.assertIn("letter case", gaps[0])
        self.assertNotIn("was not found among the templates", gaps[0])
        feat = next(f for f in self.j["features"] if f["id"] == "GET /a-b")
        self.assertEqual([r["screen"] for r in feat["renders"]], [""])        # not linked: it stays a gap
        screen = next(s for s in self.j["screens"] if s["id"] == "templates/My Page.v2.html")
        self.assertEqual(screen["routes"], [])

    def test_an_absent_template_keeps_the_plain_wording(self):
        self.assertEqual(self.gaps_for("GET /gone "), ["GET /gone renders 'nope.html', which was not found among the templates"])

    def test_two_case_variants_are_ambiguous_and_keep_the_plain_wording(self):
        self.assertEqual(self.gaps_for("GET /twice "), ["GET /twice renders 'other.html', which was not found among the templates"])

    def test_extends_with_a_name_differing_only_in_letter_case(self):
        gaps = self.gaps_for("templates/child.html extends ")
        self.assertEqual(len(gaps), 1, gaps)
        self.assertIn("templates/layout.html", gaps[0])
        self.assertIn("letter case", gaps[0])
        child = next(s for s in self.j["screens"] if s["id"] == "templates/child.html")
        self.assertEqual(child["extends"], "")                               # not linked either


CHECKS = '''from flask import Flask, abort, g, request
import db

app = Flask(__name__)


@app.route("/notes/<int:note_id>/close", methods=["POST"])
def close_note(note_id):
    if not g.user.may_close(note_id):
        abort(403)
    column = request.form["column"]
    db.execute(f"UPDATE notes SET {column} = 1 WHERE id = ?", (note_id,))
    return "ok"


@app.route("/plain")
def plain():
    return "ok"
'''


class InlineCheckAndRunTimeSqlTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp())
        root = cls.tmp / "app"
        root.mkdir(parents=True)
        (root / "app.py").write_text(CHECKS, encoding="utf-8")
        cls.j = analyze_project(root, "CheckApp").links["journeys"]
        cls.feat = next(f for f in cls.j["features"] if f["id"] == "POST /notes/<int:note_id>/close")
        cls.plain = next(f for f in cls.j["features"] if f["id"] == "GET /plain")

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def test_an_underived_inline_check_is_copied_into_the_feature(self):
        self.assertEqual(self.feat["roles"], [])
        checks = self.feat["inline_checks"]
        self.assertEqual(len(checks), 1, checks)
        self.assertEqual((checks[0]["file"], checks[0]["line"]), ("app.py", 9))
        self.assertTrue(checks[0]["inline"])
        self.assertEqual(self.plain["inline_checks"], [])

    def test_an_underived_inline_check_is_a_gap_with_file_and_line(self):
        gaps = [g for g in self.j["gaps"] if "user type" in g["what"]]
        self.assertEqual(len(gaps), 1, self.j["gaps"])
        self.assertEqual((gaps[0]["file"], gaps[0]["line"]), ("app.py", 9))
        self.assertTrue(gaps[0]["what"].startswith("POST /notes/<int:note_id>/close: "), gaps[0])
        self.assertIn("was not derived", gaps[0]["what"])
        self.assertIn("abort(401/403)", gaps[0]["what"])
        self.assertNotIn("no access check", gaps[0]["what"])

    def test_the_verb_of_a_statement_built_at_run_time_is_passed_through(self):
        dyn = [d for d in self.feat["dynamic"] if d["what"] == "SQL built at run time"]
        self.assertEqual([d["verb"] for d in dyn], ["UPDATE"])
        self.assertEqual([q["writes"] for q in self.feat["sql"] if q["writes"]], [])   # no table is named for it


SCREEN_ACCESS = '''from flask import Flask, abort, g, render_template
from auth import require_role

app = Flask(__name__)


@app.route("/member/<int:uid>")
def member(uid):
    if not g.user.may_see(uid):
        abort(403)
    return render_template("member.html")


@app.route("/about")
def about():
    return render_template("about.html")


@app.route("/both")
def both_plain():
    return render_template("both.html")


@app.route("/both/<int:uid>")
def both_checked(uid):
    if not g.user.may_see(uid):
        abort(403)
    return render_template("both.html")


@app.route("/desk")
@require_role("editor")
def desk():
    return render_template("desk.html")
'''

SCREEN_AUTH = '''from functools import wraps

from flask import abort, session


def require_role(*roles):
    def deco(fn):
        @wraps(fn)
        def inner(*a, **kw):
            if session.get("role") not in roles:
                abort(403)
            return fn(*a, **kw)
        return inner
    return deco
'''


class ScreenAccessNotDerivedTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp())
        root = cls.tmp / "app"
        (root / "templates").mkdir(parents=True)
        (root / "app.py").write_text(SCREEN_ACCESS, encoding="utf-8")
        (root / "auth.py").write_text(SCREEN_AUTH, encoding="utf-8")
        for name in ("member", "about", "both", "desk", "orphan"):
            (root / "templates" / f"{name}.html").write_text(f"<h1>{name}</h1>\n", encoding="utf-8")
        cls.j = analyze_project(root, "ScreenApp").links["journeys"]
        cls.screens = {s["id"]: s for s in cls.j["screens"]}
        cls.features = {f["id"]: f for f in cls.j["features"]}

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def test_the_synthetic_handlers_are_read_as_intended(self):
        self.assertTrue(self.features["GET /member/<int:uid>"]["inline_checks"])
        self.assertTrue(self.features["GET /both/<int:uid>"]["inline_checks"])
        self.assertEqual(self.features["GET /about"]["inline_checks"], [])
        self.assertEqual(self.features["GET /desk"]["roles"], ["editor"])

    def test_a_page_shown_only_behind_an_underived_check_names_the_feature(self):
        s = self.screens["templates/member.html"]
        self.assertEqual(s["access_not_derived"], ["GET /member/<int:uid>"])
        self.assertTrue(s["open"])                       # unchanged: nothing disappears from any page

    def test_a_page_shown_by_a_plain_handler_has_an_empty_list(self):
        s = self.screens["templates/about.html"]
        self.assertEqual(s["access_not_derived"], [])
        self.assertTrue(s["open"])

    def test_a_page_also_shown_without_any_check_has_an_empty_list(self):
        s = self.screens["templates/both.html"]
        self.assertEqual(sorted(s["routes"]), ["GET /both", "GET /both/<int:uid>"])
        self.assertEqual(s["access_not_derived"], [])
        self.assertTrue(s["open"])

    def test_a_page_behind_a_role_decorator_has_an_empty_list(self):
        s = self.screens["templates/desk.html"]
        self.assertEqual(s["access_not_derived"], [])
        self.assertEqual(s["roles"], ["editor"])
        self.assertFalse(s["open"])

    def test_every_screen_carries_the_key(self):
        self.assertEqual(self.screens["templates/orphan.html"]["access_not_derived"], [])
        self.assertTrue(all(isinstance(s.get("access_not_derived"), list) for s in self.j["screens"]))


BLUEPRINT_UNREGISTERED = '''from flask import Blueprint

pub = Blueprint("pub", __name__, url_prefix="/pub")
bare = Blueprint("bare", __name__)


@pub.route("/list")
def pub_list():
    return "ok"


@bare.route("/ping")
def ping():
    return "ok"
'''

BLUEPRINT_REGISTERED = '''from flask import Blueprint, Flask

app = Flask(__name__)
shop = Blueprint("shop", __name__)
plain = Blueprint("plain", __name__)
odd = Blueprint("odd", __name__, url_prefix="/odd")


@shop.route("/cart")
def cart():
    return "ok"


@plain.route("/hello")
def hello():
    return "ok"


@odd.route("/thing")
def thing():
    return "ok"


@app.route("/home")
def home():
    return "ok"


app.register_blueprint(shop, url_prefix="/shop")
app.register_blueprint(plain)
app.register_blueprint(odd, url_prefix=PREFIX)
'''


class UndeterminedUrlPrefixTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp())
        root = cls.tmp / "app"
        root.mkdir(parents=True)
        (root / "views.py").write_text(BLUEPRINT_UNREGISTERED, encoding="utf-8")
        (root / "main.py").write_text(BLUEPRINT_REGISTERED, encoding="utf-8")
        cls.j = analyze_project(root, "PrefixApp").links["journeys"]
        cls.ids = [f["id"] for f in cls.j["features"]]

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def prefix_gaps(self, fid: str) -> list[dict]:
        return [g for g in self.j["gaps"] if g["what"].startswith(fid + ": declared on blueprint ")]

    def test_the_paths_are_read_as_intended(self):
        for fid in ("GET /list", "GET /ping", "GET /shop/cart", "GET /hello", "GET /thing", "GET /home"):
            self.assertIn(fid, self.ids)

    def test_an_unregistered_blueprint_with_a_constructor_prefix_is_disclosed(self):
        gaps = self.prefix_gaps("GET /list")
        self.assertEqual(len(gaps), 1, self.j["gaps"])
        feat = next(f for f in self.j["features"] if f["id"] == "GET /list")
        self.assertEqual((gaps[0]["file"], gaps[0]["line"]), ("views.py", feat["line"]))   # where the route is declared
        self.assertIn("blueprint pub", gaps[0]["what"])
        self.assertIn("was not found in this file", gaps[0]["what"])
        self.assertIn("the constructor gives url_prefix '/pub'", gaps[0]["what"])
        self.assertIn("the path is shown as declared", gaps[0]["what"])

    def test_an_unregistered_blueprint_without_a_constructor_prefix_is_disclosed(self):
        gaps = self.prefix_gaps("GET /ping")
        self.assertEqual(len(gaps), 1, self.j["gaps"])
        self.assertIn("blueprint bare", gaps[0]["what"])
        self.assertIn("was not found in this file", gaps[0]["what"])
        self.assertNotIn("constructor", gaps[0]["what"])

    def test_a_registration_that_is_not_certain_is_disclosed_without_saying_it_was_not_found(self):
        gaps = self.prefix_gaps("GET /thing")
        self.assertEqual(len(gaps), 1, self.j["gaps"])
        self.assertNotIn("was not found", gaps[0]["what"])
        self.assertIn("not certain", gaps[0]["what"])
        self.assertIn("the constructor gives url_prefix '/odd'", gaps[0]["what"])

    def test_an_applied_prefix_and_a_route_on_the_application_are_not_gaps(self):
        for fid in ("GET /shop/cart", "GET /hello", "GET /home"):
            self.assertEqual(self.prefix_gaps(fid), [], fid)


if __name__ == "__main__":
    unittest.main()
