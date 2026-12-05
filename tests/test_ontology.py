"""Regression tests for handoff247/ontology.py: every relation joins two entities that exist, and a
route whose handler stops on a condition nobody derived a user type from is not called open without
saying so. Run: python -m unittest discover -s tests"""
from __future__ import annotations

import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from handoff247 import notes, ontology  # noqa: E402
from handoff247.pipeline import analyze_project  # noqa: E402

DISPLAY = "user type not derived"
QUALIFIER = "the user type it admits was not derived"
SERVED_AS_FILE = "no route found; served as a file"

AUTH = '''from functools import wraps

from flask import abort, redirect, session, url_for


def current_user():
    return session.get("user")


def allowed(sess):
    return sess.get("badge") == "gold"


def require_role(*roles):
    def decorator(fn):
        @wraps(fn)
        def inner(*args, **kwargs):
            user = current_user()
            if user is None:
                return redirect(url_for("home"))
            if user["role"] not in roles:
                abort(403)
            return fn(*args, **kwargs)
        return inner
    return decorator
'''

HEAD = '''from flask import Flask, abort, render_template, session

from auth import allowed, require_role

app = Flask(__name__)
'''

VAULT = '''

@app.route("/vault")
def vault():
    if not allowed(session):
        abort(403)
    return render_template("vault.html")
'''

DESK = '''

@app.route("/desk")
@require_role("editor")
def desk():
    return render_template("desk.html")
'''

OPEN = '''

@app.route("/")
def home():
    return render_template("home.html")


@app.route("/lobby")
def lobby():
    if not allowed(session):
        abort(403)
    return render_template("home.html")
'''


class _OntologyCase(unittest.TestCase):
    APP = ""
    TEMPLATES: dict[str, str] = {}

    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp())
        root = cls.tmp / "app"
        (root / "templates").mkdir(parents=True)
        (root / "static").mkdir()
        (root / "app.py").write_text(cls.APP, encoding="utf-8")
        (root / "auth.py").write_text(AUTH, encoding="utf-8")
        (root / "static" / "seal.png").write_bytes(b"\x89PNG\r\n\x1a\n")
        for name, text in cls.TEMPLATES.items():
            (root / "templates" / name).write_text(text, encoding="utf-8")
        cls.project = analyze_project(root, "VaultApp")
        cls.j = cls.project.links["journeys"]
        cls.onto = ontology.build(cls.project, notes.Notes())
        cls.ids = {e["id"] for e in cls.onto["entities"]}
        cls.entities = {e["id"]: e for e in cls.onto["entities"]}

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def rel(self, s: str, p: str, o: str) -> dict | None:
        return next((r for r in self.onto["relations"] if (r["s"], r["p"], r["o"]) == (s, p, o)), None)

    def check_line(self, fid: str) -> str:
        c = next(f for f in self.j["features"] if f["id"] == fid)["inline_checks"][0]
        return f"{c['file']}:{c['line']}"

    # ---- shared by every app below
    def _every_relation_joins_two_entities(self):
        loose = [r for r in self.onto["relations"] if r["s"] not in self.ids or r["o"] not in self.ids]
        self.assertEqual(loose, [])

    def _display_string_is_never_an_entity(self):
        for e in self.onto["entities"]:
            self.assertNotIn(DISPLAY, e["id"])
            self.assertNotIn(DISPLAY, e["name"])
        for r in self.onto["relations"]:
            self.assertNotIn(DISPLAY, r["s"])
            self.assertNotIn(DISPLAY, r["o"])

    def _no_routed_screen_is_called_a_file_without_a_route(self):
        routed = {"screen:" + rn["screen"] for f in self.j["features"] for rn in f["renders"] if rn.get("screen")}
        wrong = [r for r in self.onto["relations"] if r["p"] == "sees" and r["o"] in routed and r.get("label") == SERVED_AS_FILE]
        self.assertEqual(wrong, [])


class InlineCheckOnlyTests(_OntologyCase):
    """The only route without a derived user type is one that stops on a condition."""
    APP = HEAD + VAULT + DESK
    TEMPLATES = {"vault.html": '<h1>Vault</h1>\n<img src="/static/seal.png" alt="Seal">\n',
                 "desk.html": "<h1>Desk</h1>\n"}

    def test_the_synthetic_app_is_read_as_intended(self):
        vault = next(f for f in self.j["features"] if f["id"] == "GET /vault")
        desk = next(f for f in self.j["features"] if f["id"] == "GET /desk")
        self.assertEqual(vault["roles"], [])
        self.assertEqual(len(vault["inline_checks"]), 1, vault["inline_checks"])
        self.assertEqual(desk["roles"], ["editor"])
        self.assertEqual(desk["inline_checks"], [])

    def test_every_relation_joins_two_entities(self):
        self._every_relation_joins_two_entities()

    def test_display_string_is_never_an_entity(self):
        self._display_string_is_never_an_entity()

    def test_no_routed_screen_is_called_a_file_without_a_route(self):
        self._no_routed_screen_is_called_a_file_without_a_route()

    def test_open_to_of_the_checked_route_is_kept_and_qualified(self):
        r = self.rel("route:GET /vault", "openTo", "user:anyone")
        self.assertIsNotNone(r, [x for x in self.onto["relations"] if x["p"] == "openTo"])
        self.assertIn(QUALIFIER, r.get("inferred", ""))
        self.assertIn("abort(401/403) at " + self.check_line("GET /vault"), r["inferred"])
        self.assertNotIn("no role check found", r.get("label", ""))
        self.assertEqual(f"{r['file']}:{r['line']}", self.check_line("GET /vault"))

    def test_open_to_of_the_role_route_is_plain(self):
        r = self.rel("route:GET /desk", "openTo", "user:editor")
        self.assertIsNotNone(r)
        self.assertNotIn("inferred", r)
        self.assertIsNone(self.rel("route:GET /desk", "openTo", "user:anyone"))

    def test_sees_through_the_checked_route_is_qualified_in_the_same_way(self):
        r = self.rel("user:anyone", "sees", "screen:templates/vault.html")
        self.assertIsNotNone(r, [x for x in self.onto["relations"] if x["p"] == "sees"])
        self.assertEqual(r.get("label"), "GET /vault")
        self.assertIn(QUALIFIER, r.get("inferred", ""))
        self.assertIn("abort(401/403) at " + self.check_line("GET /vault"), r["inferred"])
        self.assertNotIn("count", r)                                      # one route shows it, once

    def test_sees_through_the_role_route_is_plain(self):
        r = self.rel("user:editor", "sees", "screen:templates/desk.html")
        self.assertIsNotNone(r)
        self.assertNotIn("inferred", r)
        self.assertNotIn("count", r)

    def test_the_anyone_user_type_does_not_say_no_check_was_found(self):
        e = self.entities["user:anyone"]
        self.assertNotIn("no role check was found on the routes it uses", e.get("summary", ""))
        self.assertIn("abort(401/403)", e.get("summary", ""))
        self.assertIn("not derived", e.get("summary", ""))

    def test_an_asset_seen_only_behind_the_condition_is_not_seen_by_anyone_unqualified(self):
        a = self.entities["asset:static/seal.png"]
        attrs = a.get("attrs", {})
        self.assertNotIn("anyone", attrs.get("seen_by", []))
        self.assertTrue([n for n in attrs.get("not_verified", []) if QUALIFIER in n and "templates/vault.html" in n], attrs)


class InlineCheckBesideOpenRouteTests(_OntologyCase):
    """A screen an unchecked route also shows is seen by anyone without a qualifier."""
    APP = HEAD + OPEN + VAULT + DESK
    TEMPLATES = {"home.html": "<h1>Home</h1>\n", "vault.html": "<h1>Vault</h1>\n", "desk.html": "<h1>Desk</h1>\n"}

    def test_every_relation_joins_two_entities(self):
        self._every_relation_joins_two_entities()

    def test_display_string_is_never_an_entity(self):
        self._display_string_is_never_an_entity()

    def test_no_routed_screen_is_called_a_file_without_a_route(self):
        self._no_routed_screen_is_called_a_file_without_a_route()

    def test_open_to_is_qualified_only_for_the_checked_routes(self):
        plain = self.rel("route:GET /", "openTo", "user:anyone")
        self.assertIsNotNone(plain)
        self.assertNotIn("inferred", plain)
        self.assertEqual(plain.get("label"), "no role check found")
        for fid in ("GET /vault", "GET /lobby"):
            r = self.rel("route:" + fid, "openTo", "user:anyone")
            self.assertIsNotNone(r, fid)
            self.assertIn("abort(401/403) at " + self.check_line(fid), r.get("inferred", ""))

    def test_a_screen_an_unchecked_route_shows_is_seen_without_qualifier(self):
        r = self.rel("user:anyone", "sees", "screen:templates/home.html")
        self.assertIsNotNone(r)
        self.assertNotIn("inferred", r)
        self.assertEqual(r.get("label"), "GET /")

    def test_a_screen_only_a_checked_route_shows_is_qualified(self):
        r = self.rel("user:anyone", "sees", "screen:templates/vault.html")
        self.assertIsNotNone(r)
        self.assertIn(QUALIFIER, r.get("inferred", ""))

    def test_the_anyone_user_type_counts_the_checked_routes(self):
        summary = self.entities["user:anyone"].get("summary", "")
        self.assertIn("no role check was found on the routes it uses", summary)
        self.assertIn("2 of them", summary)
        self.assertIn("abort(401/403)", summary)


if __name__ == "__main__":
    unittest.main()
